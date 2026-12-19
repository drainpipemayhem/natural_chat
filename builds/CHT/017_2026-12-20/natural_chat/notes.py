"""Spots quizzing in the stranger's recent messages and writes a hidden note for the request."""

import re

SOME_IN_A_ROW = 3
MANY_IN_A_ROW = 6
SHARING_WINDOW = 6

_QUESTION_START = re.compile(
    r"^\s*(who|whos|who's|what|whats|what's|when|where|why|how|which|is|are|do|does|did|can|"
    r"could|would|will|have|has|tell me|give me|name|list|explain|describe)\b",
    re.IGNORECASE,
)
_TEST = re.compile(
    r"first letter|each word|how many letters|spell |\bcount\b|calculate|solve|translate|"
    r"\bexplain\b|\bdefine\b|meaning of|difference between|\bfirst \d+\b|\blist\b|"
    r"\bname (all|every|the)\b|why is the|how do(es)? \w+ (work|fly|swim|walk|grow)|"
    r"what (is|are|was|were) (a|an|the) |capital of|who (was|invented|discovered|wrote)",
    re.IGNORECASE,
)
_SHARING = re.compile(r"\b(i|i'm|im|i've|ive|i'd|my|me|mine)\b", re.IGNORECASE)


def is_question(text: str) -> bool:
    return "?" in text or bool(_QUESTION_START.match(text))


def is_test(text: str) -> bool:
    return bool(_TEST.search(text))


def shares(text: str) -> bool:
    return bool(_SHARING.search(text))


def questions_in_a_row(user_messages: list[str]) -> int:
    count = 0
    for text in reversed(user_messages):
        if not is_question(text):
            break
        count += 1
    return count


def quiz_note(history: list[dict[str, str]], temperament: str | None) -> str | None:
    """A hidden note about how the stranger is acting, or None if nothing stands out."""
    user = [m["content"] for m in history if m["role"] == "user"]
    if not user:
        return None
    lines = []
    n = questions_in_a_row(user)
    if n >= SOME_IN_A_ROW:
        silent = not any(shares(text) for text in user[-SHARING_WINDOW:])
        about = " and told you nothing about themselves" if silent else ""
        lines.append(f"The stranger has asked you {n} questions in a row{about}.")
        if n >= MANY_IN_A_ROW:
            lines.append("It feels like an interrogation or a test by now.")
        how = f"your temperament ({temperament}) and mood" if temperament else "your temperament and mood"
        lines.append(f"A real person would notice. React in your own way, given {how}.")
    if is_test(user[-1]):
        lines.append(
            "Their last message is a test or a task. You're a stranger on a chat site, not a "
            "helper: you don't have to do it, and you probably wouldn't know or bother."
        )
    if not lines:
        return None
    return "(Note to you, not from the stranger: " + " ".join(lines) + ")"
