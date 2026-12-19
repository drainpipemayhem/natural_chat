import random
import unittest
from dataclasses import astuple

from natural_chat.persona.schema import Persona
from natural_chat.persona.generator import (
    FAMILIES,
    JOBS,
    QUIRKS,
    TEMPERAMENTS,
    build_request,
    parse_persona,
    pick_seeds,
)

REPLY = """```json
{"name": "Dana Kowalski", "age": 41, "location": "Tulsa", "job": "electrician",
 "life_story": "x", "relationships": ["a"], "opinions": ["b"], "writing_style": "c",
 "daily_routine": "d", "current_situation": "e", "off_limits_topics": ["f"]}
```"""


class SeedTests(unittest.TestCase):
    def test_same_seed_same_traits(self) -> None:
        self.assertEqual(pick_seeds(random.Random(42)), pick_seeds(random.Random(42)))

    def test_different_seeds_differ(self) -> None:
        picks = {repr(astuple(pick_seeds(random.Random(n)))) for n in range(20)}
        self.assertGreater(len(picks), 15)

    def test_traits_come_from_lists(self) -> None:
        seeds = pick_seeds(random.Random(7))
        self.assertTrue(19 <= seeds.age <= 78)
        self.assertTrue(seeds.location.endswith(("USA", "UK", "Canada", "Australia", "Ireland", "New Zealand", "South Africa", "Jamaica")))
        self.assertIn(seeds.job, JOBS)
        self.assertIn(seeds.family, FAMILIES)
        self.assertIn(seeds.temperament, TEMPERAMENTS)
        self.assertTrue(2 <= len(seeds.quirks) <= 3)
        self.assertLessEqual(set(seeds.quirks), set(QUIRKS))
        self.assertEqual(len(set(seeds.quirks)), len(seeds.quirks))


class ParseTests(unittest.TestCase):
    def test_parse_persona_ignores_fences(self) -> None:
        seeds = pick_seeds(random.Random(1))
        persona = parse_persona(REPLY, seeds)
        self.assertEqual(persona.name, "Dana Kowalski")
        self.assertEqual(persona.seeds, seeds)

    def test_missing_field_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "life_story"):
            parse_persona(REPLY.replace('"life_story": "x", ', ""), pick_seeds(random.Random(1)))

    def test_wrong_type_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            parse_persona(REPLY.replace('"age": 41', '"age": "old"'), pick_seeds(random.Random(1)))


class RequestTests(unittest.TestCase):
    def test_description_is_in_request(self) -> None:
        seeds = pick_seeds(random.Random(1))
        prompt = build_request(seeds, "a grumpy retired sailor")[0]["content"]
        self.assertIn("a grumpy retired sailor", prompt)
        self.assertIn("follow the description", prompt)

    def test_no_description_keeps_traits(self) -> None:
        prompt = build_request(pick_seeds(random.Random(1)))[0]["content"]
        self.assertIn("Keep every trait.", prompt)


class LanguageTests(unittest.TestCase):
    def test_language_is_in_request(self) -> None:
        prompt = build_request(pick_seeds(random.Random(1)), language="Japanese")[0]["content"]
        self.assertIn("native Japanese speaker", prompt)

    def test_english_adds_nothing(self) -> None:
        prompt = build_request(pick_seeds(random.Random(1)))[0]["content"]
        self.assertNotIn("native", prompt)

    def test_language_is_saved_on_persona(self) -> None:
        persona = parse_persona(REPLY, pick_seeds(random.Random(1)), "Spanish")
        self.assertEqual(persona.language, "Spanish")
        self.assertEqual(Persona.from_dict(persona.to_dict()).language, "Spanish")
        self.assertIn("Speaks: Spanish", persona.sheet())

    def test_old_files_are_english(self) -> None:
        data = parse_persona(REPLY, pick_seeds(random.Random(1))).to_dict()
        del data["language"]
        self.assertEqual(Persona.from_dict(data).language, "English")
