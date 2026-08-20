"""Small immutable domain values shared across use cases."""

from dataclasses import dataclass
from enum import StrEnum


class Confidence(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass(frozen=True, slots=True)
class Evidence:
    """Source-backed explanation for an extracted insight."""

    section: str
    excerpt: str
    confidence: Confidence
    inferred: bool = False


@dataclass(frozen=True, slots=True)
class Skill:
    """Normalized skill with the wording shown to the user."""

    name: str
    category: str
    evidence: Evidence
