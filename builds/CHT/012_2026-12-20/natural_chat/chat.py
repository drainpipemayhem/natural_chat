"""The Chat: personas, turns and /commands. It reports what happens through a callback."""

import time
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from natural_chat import memory
from natural_chat.config import Config
from natural_chat.guard import guarded_reply, split_parts
from natural_chat.openrouter import OpenRouterClient, OpenRouterError
from natural_chat.persona.generator import generate_persona
from natural_chat.persona.prompt import LEAVE_MARKER, build_system_prompt, pick_mood

HELP = "Commands: /quit, /new [description], /lang [language], /save, /whois"

# show(kind, text). Kinds: "them", "typing", "searching", "connected", "disconnected", "note".
Show = Callable[[str, str], None]


def strip_leave(reply: str) -> tuple[str, bool]:
    """Remove a trailing [left] marker. Returns the rest and whether they left."""
    text = reply.rstrip()
    if text.lower().endswith(LEAVE_MARKER):
        return text[: -len(LEAVE_MARKER)].rstrip(), True
    return reply, False


def typing_delay(part: str) -> float:
    """Seconds to "type" a message: longer for longer parts, a few seconds at most."""
    return min(0.6 + len(part) / 25, 4.0)


class Chat:
    def __init__(
        self,
        config: Config,
        client: OpenRouterClient,
        show: Show,
        pause: Callable[[float], None] = time.sleep,
        language: str = "English",
    ) -> None:
        self.language = language
        self.config = config
        self.client = client
        self.show = show
        self.pause = pause
        self.mood = pick_mood()
        self.session: memory.Session | None = None
        self.path: Path

    @property
    def name(self) -> str:
        return self.session.persona.name.split()[0] if self.session else ""

    def start(self, new: str | None, persona_file: Path | None) -> None:
        """Open a persona file, resume the latest one, or make a new one."""
        if persona_file:
            self.open(persona_file)
            return
        latest = None if new is not None else memory.most_recent(self.config.personas_dir)
        if latest:
            self.open(latest)
        else:
            self.new_persona(new or "")

    def new_persona(self, description: str = "") -> None:
        self.show("searching", "(making someone up...)")
        persona = generate_persona(self.client, description, language=self.language)
        self.session = memory.Session(persona=persona)
        self.mood = pick_mood()
        self.path = memory.session_path(self.config.personas_dir, persona)
        self.save()
        self.show("connected", f"(you're now chatting with {persona.name})")
        self.opening()

    def open(self, path: Path) -> None:
        self.session = memory.load(path)
        self.mood = pick_mood()
        self.path = path
        self.save()  # marks it as the most recently used
        self.show("connected", f"(you're chatting with {self.session.persona.name} again)")

    def save(self) -> None:
        if self.session:
            memory.save(self.session, self.path)

    def opening(self) -> None:
        """The persona says the first message. On failure, the user can just start instead."""
        try:
            said = self.reply()
        except (OpenRouterError, OSError) as error:
            self.show("note", f"(error: {error})")
            said = False
        if not said:
            self.show("note", "(they haven't said anything yet, say hi)")

    def handle(self, text: str) -> bool:
        """Handle one line from the user. Returns False when the chat should end."""
        text = text.strip()
        if not text:
            return True
        if text.startswith("/"):
            return self.command(text)
        try:
            self.turn(text)
        except (OpenRouterError, OSError) as error:
            self.session.history.pop()
            self.show("note", f"(error: {error})")
        return True

    def turn(self, text: str) -> None:
        self.session.add("user", text)
        memory.compact(
            self.session,
            self.config.history_token_budget,
            self.config.keep_recent_messages,
            self.client.complete,
        )
        if not self.reply():
            self.session.history.pop()
            self.show("note", "(no reply this time, try saying it differently)")

    def reply(self) -> bool:
        """Get the persona's next message, show it and save it. Returns False if none."""
        self.show("typing", "")
        now = datetime.now().astimezone()
        system_prompt = build_system_prompt(self.session.persona, now, self.mood)
        messages = self.session.build_messages(system_prompt)

        def generate(nudge: str | None) -> str:
            extra = [{"role": "system", "content": nudge}] if nudge else []
            return self.client.complete(messages + extra)

        reply = guarded_reply(generate)
        if reply is None:
            return False
        text, left = strip_leave(reply)
        if text:
            self.session.add("assistant", text)
        self.save()
        for part in split_parts(text):
            self.show("typing", "")
            self.pause(typing_delay(part))
            self.show("them", part)
        if left:
            self.show("disconnected", f"({self.name} has disconnected)")
            self.new_persona()
        return True

    def command(self, text: str) -> bool:
        """Handle a /command. Returns False when the chat should end."""
        name = text.split()[0].lower()
        if name == "/quit":
            self.save()
            return False
        if name == "/new":
            self.save()
            self.new_persona(text[len(name) :].strip())
        elif name == "/save":
            self.save()
            self.show("note", f"(saved to {self.path})")
        elif name == "/lang":
            language = text[len(name) :].strip()
            if language:
                self.language = language
                self.show("note", f"(new people will speak {language}. type /new to meet one)")
            else:
                self.show("note", f"(new people speak {self.language})")
        elif name == "/whois":
            self.show("note", self.session.persona.sheet())
        else:
            self.show("note", HELP)
        return True
