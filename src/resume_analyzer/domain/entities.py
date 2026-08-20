"""Core aggregates; persistence and provider details stay outside this module."""

from dataclasses import dataclass, field
from uuid import UUID, uuid4

from resume_analyzer.domain.value_objects import Skill


@dataclass(slots=True)
class Resume:
    """A user-owned, versioned resume submission."""

    owner_id: UUID
    filename: str
    id: UUID = field(default_factory=uuid4)
    version: int = 1
    extracted_text: str | None = None
    skills: list[Skill] = field(default_factory=list)
