import random
import tempfile
from pathlib import Path
import unittest

from natural_chat.chat import Chat, strip_leave, typing_delay
from natural_chat.config import Config
from natural_chat.memory import Session
from natural_chat.persona.generator import parse_persona, pick_seeds
from tests.test_generator import REPLY


class LeaveTests(unittest.TestCase):
    def test_marker_at_end(self) -> None:
        self.assertEqual(strip_leave("ok bye [left]"), ("ok bye", True))

    def test_marker_alone(self) -> None:
        self.assertEqual(strip_leave("[left]\n"), ("", True))

    def test_no_marker(self) -> None:
        self.assertEqual(strip_leave("i left early"), ("i left early", False))


class TypingTests(unittest.TestCase):
    def test_longer_takes_longer_but_capped(self) -> None:
        self.assertLess(typing_delay("hi"), typing_delay("a much longer message here"))
        self.assertEqual(typing_delay("x" * 1000), 4.0)


class FakeClient:
    def __init__(self, replies: list[str]) -> None:
        self.replies = replies

    def complete(self, messages: list[dict[str, str]], temperature: float = 0.9) -> str:
        return self.replies.pop(0)


def chat_with(replies: list[str]) -> tuple[Chat, list[tuple[str, str]]]:
    seen: list[tuple[str, str]] = []
    config = Config(model="m", api_key="k", personas_dir=Path(tempfile.mkdtemp()))
    chat = Chat(config, FakeClient(replies), lambda kind, text: seen.append((kind, text)), pause=lambda s: None)
    chat.session = Session(persona=parse_persona(REPLY, pick_seeds(random.Random(1))))
    chat.path = config.personas_dir / "dana.json"
    return chat, seen


class EventTests(unittest.TestCase):
    def test_typing_before_each_message(self) -> None:
        chat, seen = chat_with(["hey\n\nwhats up"])
        chat.handle("hi")
        self.assertEqual(
            seen, [("typing", ""), ("typing", ""), ("them", "hey"), ("typing", ""), ("them", "whats up")]
        )

    def test_commands_are_notes(self) -> None:
        chat, seen = chat_with([])
        chat.handle("/whois")
        self.assertEqual(seen[0][0], "note")
        self.assertIn("Dana Kowalski", seen[0][1])

    def test_quit_ends(self) -> None:
        chat, _ = chat_with([])
        self.assertFalse(chat.handle("/quit"))


class LangTests(unittest.TestCase):
    def test_lang_sets_language(self) -> None:
        chat, seen = chat_with([])
        chat.handle("/lang French")
        self.assertEqual(chat.language, "French")
        chat.handle("/lang")
        self.assertIn("French", seen[-1][1])


class ConnectionEventTests(unittest.TestCase):
    def test_leaving_then_new_stranger(self) -> None:
        chat, seen = chat_with(["ok bye [left]", REPLY, "hey"])
        chat.handle("hi")
        kinds = [kind for kind, _ in seen if kind != "typing"]
        self.assertEqual(kinds, ["them", "disconnected", "searching", "connected", "them"])
        self.assertIn(("disconnected", "(Dana has disconnected)"), seen)
