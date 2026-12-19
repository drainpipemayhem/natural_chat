import random
import unittest
from collections import Counter

from natural_chat.persona.generator import build_request, pick_seeds
from natural_chat.persona.places import PLACES, pick_place


def country(place: str) -> str:
    return place.rsplit(", ", 1)[1]


class PlaceTests(unittest.TestCase):
    def test_each_language_picks_its_countries(self) -> None:
        rng = random.Random(5)
        for language, countries in PLACES.items():
            names = {name for name, _, _ in countries}
            for _ in range(30):
                with self.subTest(language=language):
                    self.assertIn(country(pick_place(rng, language)), names)

    def test_shares_follow_weights(self) -> None:
        rng = random.Random(9)
        counts = Counter(country(pick_place(rng, "English")) for _ in range(5000))
        self.assertGreater(counts["USA"] / 5000, 0.55)
        self.assertLess(counts["Australia"] / 5000, 0.1)

    def test_case_and_aliases(self) -> None:
        rng = random.Random(1)
        self.assertTrue(pick_place(rng, "SPANISH"))
        self.assertIn(country(pick_place(rng, "Mandarin")), {"China", "Taiwan", "Singapore", "Malaysia"})

    def test_unknown_language_has_no_place(self) -> None:
        seeds = pick_seeds(random.Random(1), "Klingon")
        self.assertEqual(seeds.location, "")
        prompt = build_request(seeds, language="Klingon")[0]["content"]
        self.assertIn("Pick a believable town where Klingon is spoken", prompt)

    def test_known_language_keeps_picked_place(self) -> None:
        seeds = pick_seeds(random.Random(1), "German")
        prompt = build_request(seeds, language="German")[0]["content"]
        self.assertNotIn("Pick a believable town", prompt)
        self.assertIn(seeds.location, prompt)
