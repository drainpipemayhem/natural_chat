"""Entry point: arguments, the chat loop and /commands."""

import argparse
import sys
import time
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from natural_chat import memory
from natural_chat.config import Config, ConfigError, load_config
from natural_chat.guard import guarded_reply, split_parts
from natural_chat.openrouter import OpenRouterClient, OpenRouterError
from natural_chat.persona.generator import generate_persona
from natural_chat.persona.prompt import LEAVE_MARKER, build_system_prompt, pick_mood

HELP = "Commands: /quit, /new [description], /save, /whois"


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
        self, config: Config, client: OpenRouterClient, pause: Callable[[float], None] = time.sleep
    ) -> None:
        self.config = config
        self.client = client
        self.pause = pause
        self.mood = pick_mood()
        self.session: memory.Session
        self.path: Path

    def new_persona(self, description: str = "") -> None:
        print("(making someone up...)")
        persona = generate_persona(self.client, description)
        self.session = memory.Session(persona=persona)
        self.mood = pick_mood()
        self.path = memory.session_path(self.config.personas_dir, persona)
        self.save()
        print(f"(you're now chatting with {persona.name})")
        self.opening()

    def open(self, path: Path) -> None:
        self.session = memory.load(path)
        self.mood = pick_mood()
        self.path = path
        self.save()  # marks it as the most recently used
        print(f"(you're chatting with {self.session.persona.name} again)")

    def save(self) -> None:
        memory.save(self.session, self.path)

    def opening(self) -> None:
        """The persona says the first message. On failure, the user can just start instead."""
        try:
            said = self.reply()
        except (OpenRouterError, OSError) as error:
            print(f"(error: {error})")
            said = False
        if not said:
            print("(they haven't said anything yet, say hi)")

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
            print("(no reply this time, try saying it differently)")

    def reply(self) -> bool:
        """Get the persona's next message, show it and save it. Returns False if none."""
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
        first_name = self.session.persona.name.split()[0]
        for part in split_parts(text):
            self.pause(typing_delay(part))
            print(f"{first_name.lower()}> {part}")
        if left:
            print(f"({first_name} has disconnected)")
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
            print(f"(saved to {self.path})")
        elif name == "/whois":
            print(self.session.persona.sheet())
        else:
            print(HELP)
        return True


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="natural-chat", description="Chat with a made-up person.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--new",
        nargs="?",
        const="",
        metavar="DESCRIPTION",
        help='make a new persona, optionally like the description, e.g. --new "retired sailor"',
    )
    group.add_argument("--persona", type=Path, help="load a saved persona file")
    return parser.parse_args(argv)


def start(chat: Chat, args: argparse.Namespace) -> None:
    if args.persona:
        chat.open(args.persona)
        return
    latest = None if args.new is not None else memory.most_recent(chat.config.personas_dir)
    if latest:
        chat.open(latest)
    else:
        chat.new_persona(args.new or "")


def loop(chat: Chat) -> None:
    print(HELP)
    while True:
        try:
            text = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            chat.save()
            return
        if not text:
            continue
        if text.startswith("/"):
            if not chat.command(text):
                return
            continue
        try:
            chat.turn(text)
        except (OpenRouterError, OSError) as error:
            chat.session.history.pop()
            print(f"(error: {error})")


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    try:
        config = load_config()
    except ConfigError as error:
        sys.exit(f"error: {error}")
    client = OpenRouterClient(config.api_key, config.model)
    try:
        chat = Chat(config, client)
        start(chat, args)
        loop(chat)
    except (OpenRouterError, RuntimeError) as error:
        sys.exit(f"error: {error}")


if __name__ == "__main__":
    main()
