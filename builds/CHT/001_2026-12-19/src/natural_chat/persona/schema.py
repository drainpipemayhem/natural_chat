"""The Persona model."""

from pydantic import BaseModel, Field


class Seeds(BaseModel):
    """Random traits picked by code before the model fleshes them out."""

    age: int = Field(ge=18, le=90)
    location: str
    job: str
    family: str
    temperament: str
    quirks: list[str]


class Persona(BaseModel):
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
    seeds: Seeds | None = None

    def sheet(self) -> str:
        """A readable summary for /whois."""
        lines = [
            f"{self.name}, {self.age}, {self.job} in {self.location}",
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
