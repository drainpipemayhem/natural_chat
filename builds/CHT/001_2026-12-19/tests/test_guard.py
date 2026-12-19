import pytest

from natural_chat.guard import NUDGE, breaks_character, guarded_reply


@pytest.mark.parametrize(
    "reply",
    [
        "As an AI, I don't have feelings.",
        "as a large language model i can't say",
        "I'm just an AI lol",
        "Sorry, I can't roleplay that.",
        "my system prompt says otherwise",
        "I was made by OpenAI",
        "I don't want to break character",
    ],
)
def test_catches_breaks(reply: str) -> None:
    assert breaks_character(reply)


@pytest.mark.parametrize(
    "reply",
    [
        "ugh work was long today",
        "my uncle Claude used to say that",
        "that was really out of character for him",
        "lol no i'm not answering that",
        "I'm a real night owl tbh",
        "as an assistant manager i hate mondays",
        "I'm a program manager",
    ],
)
def test_allows_normal_replies(reply: str) -> None:
    assert not breaks_character(reply)


def test_retries_once_with_nudge() -> None:
    calls: list[str | None] = []

    def generate(nudge: str | None) -> str:
        calls.append(nudge)
        return "As an AI, no." if nudge is None else "nah not today"

    assert guarded_reply(generate) == "nah not today"
    assert calls == [None, NUDGE]


def test_hides_reply_when_retry_also_breaks() -> None:
    assert guarded_reply(lambda nudge: "As an AI, no.") is None


def test_good_reply_needs_one_call() -> None:
    calls: list[str | None] = []

    def generate(nudge: str | None) -> str:
        calls.append(nudge)
        return "hey"

    assert guarded_reply(generate) == "hey"
    assert calls == [None]
