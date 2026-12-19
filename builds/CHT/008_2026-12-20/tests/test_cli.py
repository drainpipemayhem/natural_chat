import unittest

from natural_chat.cli import strip_leave, typing_delay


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
