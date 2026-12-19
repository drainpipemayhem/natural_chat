import unittest

from natural_chat.memory import CONNECT_NOTE
from natural_chat.notes import is_question, is_test, questions_in_a_row, quiz_note, shares
from tests.test_chat import chat_with


def chat(*user: str) -> list[dict[str, str]]:
    history = []
    for text in user:
        history += [{"role": "user", "content": text}, {"role": "assistant", "content": "ok"}]
    return history[:-1]  # ends on the user's message


class SpottingTests(unittest.TestCase):
    def test_questions(self) -> None:
        for text in ["how old are you", "do you want kids", "tell me something", "u ok?"]:
            with self.subTest(text=text):
                self.assertTrue(is_question(text))
        for text in ["makes sense", "i'm a nurse", "lol"]:
            with self.subTest(text=text):
                self.assertFalse(is_question(text))

    def test_tests(self) -> None:
        for text in [
            'what is the first letter of each word in this sentence',
            "how do birds fly", "why is the sky blue", "what are the first 10 presidents of america",
            "explain gravity", "what is the capital of peru",
        ]:
            with self.subTest(text=text):
                self.assertTrue(is_test(text))
        for text in ["what is up", "what's your name", "how are you", "do you like birds"]:
            with self.subTest(text=text):
                self.assertFalse(is_test(text))

    def test_sharing(self) -> None:
        self.assertTrue(shares("im bored at work"))
        self.assertFalse(shares("how do spiders walk"))

    def test_counts_only_the_latest_run(self) -> None:
        self.assertEqual(questions_in_a_row(["who are you", "cool", "why", "how", "what?"]), 3)


class NoteTests(unittest.TestCase):
    def test_no_note_for_normal_chat(self) -> None:
        self.assertIsNone(quiz_note(chat("hey", "im bored lol", "you?"), "warm and chatty"))

    def test_note_from_three_in_a_row(self) -> None:
        note = quiz_note(chat("how old are you", "where do you live", "do you have pets"), "dry")
        self.assertIn("3 questions in a row", note)
        self.assertIn("told you nothing about themselves", note)
        self.assertIn("(dry)", note)
        self.assertNotIn("interrogation", note)

    def test_stronger_from_six(self) -> None:
        note = quiz_note(chat(*["why?"] * 6), None)
        self.assertIn("interrogation", note)

    def test_sharing_softens_note(self) -> None:
        note = quiz_note(chat("i work nights", "who are you", "where are you", "how old?"), None)
        self.assertNotIn("told you nothing", note)

    def test_test_message_alone(self) -> None:
        note = quiz_note(chat("hey", "why is the sky blue"), None)
        self.assertIn("not a helper", note)
        self.assertNotIn("in a row", note)


class ChatUsesNoteTests(unittest.TestCase):
    def test_note_sent_but_not_saved(self) -> None:
        chat_obj, _ = chat_with(["no idea lol"])
        sent: list[list[dict[str, str]]] = []
        complete = chat_obj.client.complete
        chat_obj.client.complete = lambda messages, temperature=0.9: (sent.append(messages), complete(messages))[1]
        chat_obj.handle("why is the sky blue")
        self.assertIn("not a helper", sent[0][-1]["content"])
        self.assertEqual(sent[0][-1]["role"], "system")
        self.assertNotIn("not a helper", str(chat_obj.session.history))
        self.assertNotIn(CONNECT_NOTE["content"], str(chat_obj.session.history))
