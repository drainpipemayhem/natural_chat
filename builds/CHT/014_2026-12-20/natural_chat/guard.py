"""Catches replies that break character or sound like an assistant."""

import re
from collections.abc import Callable

BREAK_PATTERNS = [
    r"\bas an? (ai|a\.i\.|artificial intelligence|language model|llm|chatbot)\b",
    r"\b(large )?language model\b",
    r"\bi('m| am) (just )?an? (ai|a\.i\.|bot|chatbot)\b",
    r"\bi (can't|cannot|can not|won't) (role-?play|pretend)\b",
    r"\b(system prompt|my prompt)\b",
    r"\b(openai|anthropic|chatgpt|gpt-\d)\b",
    r"\bmy (training data|instructions)\b",
    r"\b(fourth wall|break(ing)? character|stay(ing)? in character)\b",
    r"\bi('m| am) (not|n't) (a )?real (person|human)\b",
]
STIFF_PATTERNS = [
    r"\bgreat question\b",
    r"\bhappy to (help|go there|chat about)\b",
    r"\bfair enough\b",
    r"\bthat'?s a (great|good|fair|really good) point\b",
    r"\bnobody really knows\b",
    r"\bi hear you\b",
    r"\bthat (sounds|must be) (really )?(hard|tough|difficult)\b",
]
_BREAKS = [re.compile(p, re.IGNORECASE) for p in BREAK_PATTERNS]
_STIFF = [re.compile(p, re.IGNORECASE) for p in STIFF_PATTERNS]

MAX_CHARS = 300
MAX_PARTS = 3

NUDGE = (
    "Your last reply slipped out of character. Reply again as yourself, a real person, "
    "with no mention of AI, models, prompts or roleplay."
)
STIFF_NUDGE = (
    "Your last reply sounded like an assistant, not a person texting a stranger. Reply again: "
    "much shorter, casual, a gut reaction in your own style. No hedging, no summing up, "
    "and you don't have to ask a question."
)


def split_parts(reply: str) -> list[str]:
    """Split a reply into separate messages at blank lines."""
    return [part.strip() for part in re.split(r"\n\s*\n", reply) if part.strip()]


def breaks_character(reply: str) -> bool:
    return any(p.search(reply) for p in _BREAKS)


def sounds_stiff(reply: str) -> bool:
    too_long = len(reply) > MAX_CHARS or len(split_parts(reply)) > MAX_PARTS
    return too_long or any(p.search(reply) for p in _STIFF)


def guarded_reply(generate: Callable[[str | None], str]) -> str | None:
    """Call generate(None); if that breaks character or sounds stiff, retry once with a nudge.

    Returns None if the retry still breaks character, so that reply is never shown.
    A retry that is only stiff is shown anyway.
    """
    reply = generate(None)
    if breaks_character(reply):
        retry = generate(NUDGE)
    elif sounds_stiff(reply):
        retry = generate(STIFF_NUDGE)
    else:
        return reply
    return None if breaks_character(retry) else retry
