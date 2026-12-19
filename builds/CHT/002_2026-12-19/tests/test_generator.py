import random

from natural_chat.persona.generator import (
    FAMILIES,
    JOBS,
    LOCATIONS,
    QUIRKS,
    TEMPERAMENTS,
    parse_persona,
    pick_seeds,
)


def test_same_seed_same_traits() -> None:
    assert pick_seeds(random.Random(42)) == pick_seeds(random.Random(42))


def test_different_seeds_differ() -> None:
    picks = {pick_seeds(random.Random(n)).model_dump_json() for n in range(20)}
    assert len(picks) > 15


def test_traits_come_from_lists() -> None:
    seeds = pick_seeds(random.Random(7))
    assert 19 <= seeds.age <= 78
    assert seeds.location in LOCATIONS
    assert seeds.job in JOBS
    assert seeds.family in FAMILIES
    assert seeds.temperament in TEMPERAMENTS
    assert 2 <= len(seeds.quirks) <= 3
    assert set(seeds.quirks) <= set(QUIRKS)
    assert len(set(seeds.quirks)) == len(seeds.quirks)


def test_parse_persona_ignores_fences() -> None:
    seeds = pick_seeds(random.Random(1))
    reply = """```json
{"name": "Dana Kowalski", "age": 41, "location": "Tulsa", "job": "electrician",
 "life_story": "x", "relationships": ["a"], "opinions": ["b"], "writing_style": "c",
 "daily_routine": "d", "current_situation": "e", "off_limits_topics": ["f"]}
```"""
    persona = parse_persona(reply, seeds)
    assert persona.name == "Dana Kowalski"
    assert persona.seeds == seeds
