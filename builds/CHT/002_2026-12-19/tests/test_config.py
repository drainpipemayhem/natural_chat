from pathlib import Path

import pytest

from natural_chat.config import (
    ConfigError,
    find_dotenv,
    load_model,
    parse_dotenv,
    parse_model_text,
)


def test_first_real_line_wins() -> None:
    text = "# comment\n\n  openai/gpt-x  \nanthropic/claude-sonnet-5-5\n"
    assert parse_model_text(text) == "openai/gpt-x"


def test_only_comments_and_blanks() -> None:
    assert parse_model_text("# nothing\n\n   \n# here\n") is None


def test_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="not found"):
        load_model(tmp_path / "model.txt")


def test_empty_file(tmp_path: Path) -> None:
    path = tmp_path / "model.txt"
    path.write_text("# just a comment\n")
    with pytest.raises(ConfigError, match="no model slug"):
        load_model(path)


def test_dotenv() -> None:
    text = "# c\nexport OPENROUTER_API_KEY='sk-1'\nOTHER=x\nbad line\n"
    assert parse_dotenv(text) == {"OPENROUTER_API_KEY": "sk-1", "OTHER": "x"}


def test_finds_dotenv_in_folder_above(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("OPENROUTER_API_KEY=sk\n")
    build = tmp_path / "builds" / "CHT" / "001"
    build.mkdir(parents=True)
    assert find_dotenv(build) == tmp_path / ".env"


def test_nearest_dotenv_wins(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("")
    inner = tmp_path / "inner"
    inner.mkdir()
    (inner / ".env").write_text("")
    assert find_dotenv(inner) == inner / ".env"
