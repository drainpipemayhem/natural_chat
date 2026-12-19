import unittest

from natural_chat.guard import (
    NUDGE,
    STIFF_NUDGE,
    breaks_character,
    guarded_reply,
    sounds_stiff,
    split_parts,
)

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


STIFF = [
    "Great question! I think it depends.",
    "fair enough mate",
    "honestly nobody really knows where it lands",
    "that's a good point though",
    "x" * 301,
    "one\n\ntwo\n\nthree\n\nfour",
]

CASUAL = [
    "lol no",
    "ugh work was long today\n\nanyway whats up",
    "nah i reckon thats rubbish",
]


class StiffTests(unittest.TestCase):
    def test_catches_stiff(self) -> None:
        for reply in STIFF:
            with self.subTest(reply=reply):
                self.assertTrue(sounds_stiff(reply))

    def test_allows_casual(self) -> None:
        for reply in CASUAL:
            with self.subTest(reply=reply):
                self.assertFalse(sounds_stiff(reply))

    def test_retries_stiff_with_its_nudge(self) -> None:
        calls: list[str | None] = []

        def generate(nudge: str | None) -> str:
            calls.append(nudge)
            return "Great question!" if nudge is None else "lol idk"

        self.assertEqual(guarded_reply(generate), "lol idk")
        self.assertEqual(calls, [None, STIFF_NUDGE])

    def test_shows_stiff_retry_anyway(self) -> None:
        self.assertEqual(guarded_reply(lambda nudge: "fair enough"), "fair enough")


class SplitTests(unittest.TestCase):
    def test_splits_at_blank_lines(self) -> None:
        self.assertEqual(split_parts("hey\n\n  \nwhats up\nok"), ["hey", "whats up\nok"])

    def test_empty(self) -> None:
        self.assertEqual(split_parts("  "), [])
