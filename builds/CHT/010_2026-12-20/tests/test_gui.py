import unittest

from natural_chat.gui import Events


class EventsTests(unittest.TestCase):
    def test_since_returns_only_new(self) -> None:
        events = Events()
        events("note", "a")
        events("them", "b")
        self.assertEqual([e["text"] for e in events.since(0)], ["a", "b"])
        self.assertEqual(events.since(1), [{"kind": "them", "text": "b", "name": ""}])
        self.assertEqual(events.since(2), [])
