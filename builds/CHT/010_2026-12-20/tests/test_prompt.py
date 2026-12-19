import random
import unittest
from datetime import datetime

from natural_chat.persona.generator import parse_persona, pick_seeds
from natural_chat.persona.prompt import LEAVE_MARKER, MOODS, build_system_prompt, pick_mood
from tests.test_generator import REPLY


class PromptTests(unittest.TestCase):
    def test_mood_and_leave_marker_in_prompt(self) -> None:
        persona = parse_persona(REPLY, pick_seeds(random.Random(1)))
        mood = pick_mood(random.Random(3))
        self.assertIn(mood, MOODS)
        prompt = build_system_prompt(persona, datetime(2026, 12, 20, 21, 5), mood)
        self.assertIn(mood, prompt)
        self.assertIn(LEAVE_MARKER, prompt)

    def test_language_in_prompt(self) -> None:
        persona = parse_persona(REPLY, pick_seeds(random.Random(1)), "German")
        prompt = build_system_prompt(persona, datetime(2026, 12, 20, 21, 5), "tired")
        self.assertIn("you write in German", prompt)
