"""Chat history, the running summary, and saving both with the persona."""

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from natural_chat.openrouter import Message
from natural_chat.persona.schema import Persona

Complete = Callable[[list[Message]], str]

# Models need a user message first. This stands in for the chat site's "connected" line.
CONNECT_NOTE: Message = {
    "role": "user",
    "content": "(You're now chatting with a random stranger. Say hi!)",
}


@dataclass
class Session:
    """A persona plus everything said with it. Saved as one JSON file."""

    persona: Persona
    summary: str = ""
    history: list[dict[str, str]] = field(default_factory=list)

    def to_json(self) -> str:
        data = {"persona": self.persona.to_dict(), "summary": self.summary, "history": self.history}
        return json.dumps(data, indent=2, ensure_ascii=False)

    @classmethod
    def from_json(cls, text: str) -> "Session":
        data = json.loads(text)
        return cls(
            persona=Persona.from_dict(data["persona"]),
            summary=data.get("summary", ""),
            history=data.get("history", []),
        )

    def add(self, role: str, content: str) -> None:
        self.history.append({"role": role, "content": content})

    def build_messages(self, system_prompt: str) -> list[Message]:
        messages = [{"role": "system", "content": system_prompt}]
        if self.summary:
            note = f"What happened earlier in your chats with this person:\n{self.summary}"
            messages.append({"role": "system", "content": note})
        if not self.history or self.history[0]["role"] == "assistant":
            messages.append(CONNECT_NOTE)
        return messages + self.history


def estimate_tokens(messages: list[dict[str, str]]) -> int:
    return sum(len(m["content"]) for m in messages) // 4


def compact(session: Session, budget: int, keep_recent: int, complete: Complete) -> bool:
    """Fold the oldest turns into the summary when history is over budget. Returns True if done."""
    if estimate_tokens(session.history) <= budget or len(session.history) <= keep_recent:
        return False
    old, recent = session.history[:-keep_recent], session.history[-keep_recent:]
    transcript = "\n".join(f"{m['role']}: {m['content']}" for m in old)
    request = (
        f"You are keeping notes for {session.persona.name}. Merge the earlier notes and the new "
        "chat into one short summary of facts, events, promises and feelings worth remembering. "
        "Write it from their point of view, in plain sentences.\n\n"
        f"Earlier notes:\n{session.summary or '(none)'}\n\nNew chat:\n{transcript}"
    )
    session.summary = complete([{"role": "user", "content": request}])
    session.history = recent
    return True


def session_path(personas_dir: Path, persona: Persona) -> Path:
    slug = "".join(c if c.isalnum() else "_" for c in persona.name.lower()).strip("_")
    path = personas_dir / f"{slug}.json"
    counter = 2
    while path.exists() and Session.from_json(path.read_text(encoding="utf-8")).persona != persona:
        path = personas_dir / f"{slug}_{counter}.json"
        counter += 1
    return path


def save(session: Session, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(session.to_json(), encoding="utf-8")


def load(path: Path) -> Session:
    return Session.from_json(path.read_text(encoding="utf-8"))


def most_recent(personas_dir: Path) -> Path | None:
    files = list(personas_dir.glob("*.json")) if personas_dir.is_dir() else []
    return max(files, key=lambda p: p.stat().st_mtime, default=None)
