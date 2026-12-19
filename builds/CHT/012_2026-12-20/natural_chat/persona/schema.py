"""The Persona and Seeds dataclasses."""

from dataclasses import asdict, dataclass, fields
from typing import Any


@dataclass
class Seeds:
    """Random traits picked by code before the model fleshes them out."""

    age: int
    location: str
    job: str
    family: str
    temperament: str
    quirks: list[str]


@dataclass
class Persona:
    name: str
    age: int
    location: str
    job: str
    life_story: str
    relationships: list[str]
    opinions: list[str]
    writing_style: str
    daily_routine: str
    current_situation: str
    off_limits_topics: list[str]
    language: str = "English"
    seeds: Seeds | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Persona":
        """Build a Persona from JSON data. Raises ValueError if a field is missing or wrong."""
        values = {}
        for field in fields(cls):
            if field.name in ("seeds", "language"):
                continue
            if field.name not in data:
                raise ValueError(f"persona is missing {field.name!r}")
            values[field.name] = _check(field.name, data[field.name])
        seeds = data.get("seeds")
        language = str(data.get("language") or "English")
        return cls(**values, language=language, seeds=Seeds(**seeds) if seeds else None)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def sheet(self) -> str:
        """A readable summary for /whois."""
        lines = [
            f"{self.name}, {self.age}, {self.job} in {self.location}",
            f"Speaks: {self.language}",
            "",
            f"Life story: {self.life_story}",
            f"Now: {self.current_situation}",
            f"Routine: {self.daily_routine}",
            f"Writes like: {self.writing_style}",
            "Relationships:",
            *(f"  - {r}" for r in self.relationships),
            "Opinions:",
            *(f"  - {o}" for o in self.opinions),
            "Won't discuss:",
            *(f"  - {t}" for t in self.off_limits_topics),
        ]
        return "\n".join(lines)


_LIST_FIELDS = {"relationships", "opinions", "off_limits_topics"}


def _check(name: str, value: Any) -> Any:
    if name == "age":
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("persona age must be a whole number")
        return value
    if name in _LIST_FIELDS:
        if not isinstance(value, list):
            raise ValueError(f"persona {name} must be a list")
        return [str(item) for item in value]
    if not isinstance(value, str):
        raise ValueError(f"persona {name} must be text")
    return value
