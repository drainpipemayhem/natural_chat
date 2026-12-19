"""Catches replies that break character."""

import re
from collections.abc import Callable

PATTERNS = [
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
_COMPILED = [re.compile(p, re.IGNORECASE) for p in PATTERNS]

NUDGE = (
    "Your last reply slipped out of character. Reply again as yourself, a real person, "
    "with no mention of AI, models, prompts or roleplay."
)


def breaks_character(reply: str) -> bool:
    return any(p.search(reply) for p in _COMPILED)


def guarded_reply(generate: Callable[[str | None], str]) -> str | None:
    """Call generate(None); if that breaks character, retry once with generate(NUDGE).

    Returns None if both tries break character, so the bad reply is never shown.
    """
    reply = generate(None)
    if not breaks_character(reply):
        return reply
    retry = generate(NUDGE)
    return None if breaks_character(retry) else retry
