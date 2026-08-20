"""Dependency inversion contracts implemented by infrastructure adapters."""

from collections.abc import Sequence
from typing import Any, Protocol


class DocumentParser(Protocol):
    def extract_text(self, content: bytes, filename: str) -> str: ...


class AIAnalysisPort(Protocol):
    def analyze(self, resume_text: str) -> Any: ...


class ResumeRepository(Protocol):
    def save(self, resume: object) -> None: ...


class RoleProvider(Protocol):
    def required_skills(self, role: str) -> Sequence[str]: ...
