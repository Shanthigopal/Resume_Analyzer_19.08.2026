"""Resume analysis orchestration."""

import logging

from resume_analyzer.application.errors import InvalidUploadError
from resume_analyzer.domain.ports import AIAnalysisPort, DocumentParser
from resume_analyzer.infrastructure.ai.schemas import ResumeAnalysis

logger = logging.getLogger(__name__)

MAX_RESUME_CHARACTERS = 25_000
MIN_RESUME_CHARACTERS = 50


class ResumeAnalysisService:
    """Coordinate parsing, AI analysis, validation, and persistence ports."""

    def __init__(self, ai: AIAnalysisPort, parser: DocumentParser | None = None) -> None:
        self._parser = parser
        self._ai = ai

    def analyze(self, content: bytes, filename: str) -> ResumeAnalysis:
        """Analyze a document through injected ports."""
        if self._parser is None:
            raise InvalidUploadError("Document uploads are not configured in this deployment.")
        text = self._parser.extract_text(content, filename)
        return self.analyze_text(text)

    def analyze_text(self, resume_text: str) -> ResumeAnalysis:
        """Validate and analyze pasted resume text."""
        normalized_text = resume_text.strip()
        if len(normalized_text) < MIN_RESUME_CHARACTERS:
            raise InvalidUploadError(
                f"Resume text must contain at least {MIN_RESUME_CHARACTERS} characters."
            )
        if len(normalized_text) > MAX_RESUME_CHARACTERS:
            raise InvalidUploadError(
                f"Resume text must not exceed {MAX_RESUME_CHARACTERS:,} characters."
            )
        logger.info("Starting resume analysis", extra={"resume_characters": len(normalized_text)})
        return self._ai.analyze(normalized_text)
