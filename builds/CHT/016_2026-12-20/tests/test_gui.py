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

    def test_since_waits_for_new_event(self) -> None:
        import threading

        events = Events()
        threading.Timer(0.05, events, args=("them", "hi")).start()
        self.assertEqual([e["text"] for e in events.since(0, wait=5)], ["hi"])

    def test_since_gives_up_after_wait(self) -> None:
        self.assertEqual(Events().since(0, wait=0.01), [])
