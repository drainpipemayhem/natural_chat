import unittest

from natural_chat.guard import NUDGE, breaks_character, guarded_reply

BREAKS = [
    "As an AI, I don't have feelings.",
    "as a large language model i can't say",
    "I'm just an AI lol",
    "Sorry, I can't roleplay that.",
    "my system prompt says otherwise",
    "I was made by OpenAI",
    "I don't want to break character",
]

NORMAL = [
    "ugh work was long today",
    "my uncle Claude used to say that",
    "that was really out of character for him",
    "lol no i'm not answering that",
    "I'm a real night owl tbh",
    "as an assistant manager i hate mondays",
    "I'm a program manager",
]


class GuardTests(unittest.TestCase):
    def test_catches_breaks(self) -> None:
        for reply in BREAKS:
            with self.subTest(reply=reply):
                self.assertTrue(breaks_character(reply))

    def test_allows_normal_replies(self) -> None:
        for reply in NORMAL:
            with self.subTest(reply=reply):
                self.assertFalse(breaks_character(reply))

    def test_retries_once_with_nudge(self) -> None:
        calls: list[str | None] = []

        def generate(nudge: str | None) -> str:
            calls.append(nudge)
            return "As an AI, no." if nudge is None else "nah not today"

        self.assertEqual(guarded_reply(generate), "nah not today")
        self.assertEqual(calls, [None, NUDGE])

    def test_hides_reply_when_retry_also_breaks(self) -> None:
        self.assertIsNone(guarded_reply(lambda nudge: "As an AI, no."))

    def test_good_reply_needs_one_call(self) -> None:
        calls: list[str | None] = []

        def generate(nudge: str | None) -> str:
            calls.append(nudge)
            return "hey"

        self.assertEqual(guarded_reply(generate), "hey")
        self.assertEqual(calls, [None])
