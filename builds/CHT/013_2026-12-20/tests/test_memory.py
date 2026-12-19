import random
import unittest

from natural_chat.memory import CONNECT_NOTE, Session
from natural_chat.persona.generator import parse_persona, pick_seeds
from tests.test_generator import REPLY


def new_session() -> Session:
    return Session(persona=parse_persona(REPLY, pick_seeds(random.Random(1))))


class ConnectNoteTests(unittest.TestCase):
    def test_empty_history_gets_note(self) -> None:
        messages = new_session().build_messages("sys")
        self.assertEqual(messages[-1], CONNECT_NOTE)

    def test_note_before_persona_opener(self) -> None:
        session = new_session()
        session.add("assistant", "hey")
        messages = session.build_messages("sys")
        self.assertEqual(messages[-2:], [CONNECT_NOTE, {"role": "assistant", "content": "hey"}])

    def test_no_note_when_user_spoke_first(self) -> None:
        session = new_session()
        session.add("user", "hi")
        self.assertNotIn(CONNECT_NOTE, session.build_messages("sys"))

    def test_note_is_not_saved(self) -> None:
        session = new_session()
        session.build_messages("sys")
        self.assertEqual(session.history, [])
