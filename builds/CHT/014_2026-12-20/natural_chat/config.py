"""Loads model.txt and environment settings."""

import os
from dataclasses import dataclass
from pathlib import Path


class ConfigError(Exception):
    """Raised when required configuration is missing."""


@dataclass(frozen=True)
class Config:
    model: str
    api_key: str
    personas_dir: Path = Path("personas")
    history_token_budget: int = 6000
    keep_recent_messages: int = 12


def parse_model_text(text: str) -> str | None:
    """Return the first line that isn't blank or a # comment."""
    for line in text.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            return stripped
    return None


def load_model(path: Path) -> str:
    if not path.is_file():
        raise ConfigError(f"{path} not found. Put an OpenRouter model slug in it.")
    model = parse_model_text(path.read_text(encoding="utf-8"))
    if model is None:
        raise ConfigError(f"{path} has no model slug. Add one, e.g. anthropic/claude-sonnet-5-5.")
    return model


def parse_dotenv(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, _, value = stripped.removeprefix("export ").partition("=")
        values[key.strip()] = value.strip().strip("'\"")
    return values


def find_dotenv(start: Path) -> Path | None:
    """Return the first .env in start or a folder above it."""
    for folder in [start, *start.parents]:
        candidate = folder / ".env"
        if candidate.is_file():
            return candidate
    return None


def load_api_key(start: Path) -> str:
    key = os.environ.get("OPENROUTER_API_KEY")
    dotenv_path = None if key else find_dotenv(start.resolve())
    if dotenv_path:
        key = parse_dotenv(dotenv_path.read_text(encoding="utf-8")).get("OPENROUTER_API_KEY")
    if not key:
        raise ConfigError("OPENROUTER_API_KEY is not set. Add it to the environment or .env.")
    return key


def load_config(root: Path = Path(".")) -> Config:
    return Config(
        model=load_model(root / "model.txt"),
        api_key=load_api_key(root),
        personas_dir=root / "personas",
    )
