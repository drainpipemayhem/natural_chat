"""Makes a random persona: code picks the traits, one model call fills in the rest."""

import json
import random
from dataclasses import asdict

from natural_chat.openrouter import OpenRouterClient
from natural_chat.persona.schema import Persona, Seeds

LOCATIONS = [
    "Tulsa, Oklahoma", "Leeds, England", "Cork, Ireland", "Duluth, Minnesota",
    "Wollongong, Australia", "Hamilton, Ontario", "Dunedin, New Zealand", "El Paso, Texas",
    "Bristol, England", "Spokane, Washington", "Glasgow, Scotland", "Mobile, Alabama",
    "Halifax, Nova Scotia", "Fresno, California", "Cardiff, Wales", "Rochester, New York",
    "Townsville, Australia", "Pittsburgh, Pennsylvania", "Winnipeg, Manitoba",
    "Asheville, North Carolina",
]
JOBS = [
    "dental hygienist", "long-haul trucker", "high school chemistry teacher", "line cook",
    "insurance claims adjuster", "electrician", "night-shift nurse", "bookkeeper", "barista",
    "warehouse supervisor", "retired postal worker", "veterinary technician", "bus driver",
    "real estate agent", "IT help desk tech", "hairdresser", "landscaper", "pharmacist",
    "grad student in linguistics", "stay-at-home parent", "car mechanic", "librarian",
    "call center agent", "roofer", "physical therapist", "unemployed, between jobs",
]
FAMILIES = [
    "single, lives alone", "married with two young kids", "divorced, shares custody of one teen",
    "lives with a long-term partner, no kids", "widowed, grown children nearby",
    "lives with parents again", "engaged, planning a small wedding", "single parent of a toddler",
    "married, kids moved out", "has roommates, recently out of a long relationship",
]
TEMPERAMENTS = [
    "dry and sarcastic", "warm and chatty", "anxious but kind", "blunt and impatient",
    "laid-back and goofy", "reserved, slow to open up", "upbeat but easily distracted",
    "grumpy with a soft side", "earnest and curious", "guarded and skeptical",
]
QUIRKS = [
    "obsessed with a niche board game", "always mentions their dog", "types in all lowercase",
    "overuses 'lol'", "terrible at spelling", "corrects other people's grammar",
    "into birdwatching", "complains about their knee", "addicted to true crime podcasts",
    "big fan of a local sports team", "trying to quit smoking", "bakes when stressed",
    "uses lots of ellipses", "collects vintage cameras", "plays bass in a bad band",
    "never uses punctuation", "suspicious of technology", "learning Spanish on an app",
]

PERSONA_FIELDS = (
    "name (string), age (int), location (string), job (string), life_story (string), "
    "relationships (list of strings), opinions (list of strings), writing_style (string: words "
    "they use, typing habits, punctuation and capitalization), daily_routine (string), "
    "current_situation (string: what's going on in their life right now), "
    "off_limits_topics (list of strings: things they won't talk about)"
)


def pick_seeds(rng: random.Random) -> Seeds:
    return Seeds(
        age=rng.randint(19, 78),
        location=rng.choice(LOCATIONS),
        job=rng.choice(JOBS),
        family=rng.choice(FAMILIES),
        temperament=rng.choice(TEMPERAMENTS),
        quirks=rng.sample(QUIRKS, k=rng.randint(2, 3)),
    )


def language_note(language: str) -> str:
    if language.strip().lower() == "english":
        return ""
    return (
        f"They are a native {language} speaker and chat in {language}. They live somewhere "
        f"{language} is spoken: this overrides the location trait. Their name fits too, and "
        f"writing_style describes how they type in {language}.\n\n"
    )


def build_request(
    seeds: Seeds, description: str = "", language: str = "English"
) -> list[dict[str, str]]:
    if description:
        wanted = (
            f"The person must fit this description: {description}\n"
            "Where a trait below clashes with the description, follow the description. "
            "Keep the other traits.\n\n"
        )
    else:
        wanted = "Keep every trait.\n\n"
    prompt = (
        "Invent a specific, ordinary, believable person from these traits. "
        "Give them a non-obvious name that fits their age and place, and concrete details "
        "(names of people, places, events), not generic ones.\n"
        f"{wanted}"
        f"{language_note(language)}"
        f"Traits: {json.dumps(asdict(seeds))}\n\n"
        f"Reply with only a JSON object with these keys: {PERSONA_FIELDS}."
    )
    return [{"role": "user", "content": prompt}]


def parse_persona(text: str, seeds: Seeds, language: str = "English") -> Persona:
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no JSON object in reply")
    data = json.loads(text[start : end + 1])
    if not isinstance(data, dict):
        raise ValueError("reply JSON is not an object")
    persona = Persona.from_dict(data)
    persona.seeds = seeds
    persona.language = language
    return persona


def generate_persona(
    client: OpenRouterClient,
    description: str = "",
    rng: random.Random | None = None,
    language: str = "English",
) -> Persona:
    seeds = pick_seeds(rng or random.Random())
    request = build_request(seeds, description, language)
    last_error: Exception | None = None
    for _ in range(2):
        try:
            return parse_persona(client.complete(request, temperature=1.0), seeds, language)
        except ValueError as error:
            last_error = error
    raise RuntimeError(f"couldn't generate a persona: {last_error}")
