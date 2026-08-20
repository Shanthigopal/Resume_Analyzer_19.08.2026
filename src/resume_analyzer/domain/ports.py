"""Dependency inversion contracts implemented by infrastructure adapters."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from resume_analyzer.infrastructure.ai.schemas import ResumeAnalysis


class DocumentParser(Protocol):
    def extract_text(self, content: bytes, filename: str) -> str: ...


class AIAnalysisPort(Protocol):
    def analyze(self, resume_text: str) -> ResumeAnalysis: ...


class ResumeRepository(Protocol):
    def save(self, resume: object) -> None: ...


class RoleProvider(Protocol):
    def required_skills(self, role: str) -> Sequence[str]: ...
