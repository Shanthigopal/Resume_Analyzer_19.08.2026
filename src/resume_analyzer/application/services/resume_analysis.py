"""Resume analysis orchestration."""

import logging

from resume_analyzer.application.errors import (
    AIContractError,
    ConsentRequiredError,
    InvalidUploadError,
)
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

    def analyze(
        self,
        content: bytes,
        filename: str,
        *,
        consent_granted: bool = False,
    ) -> ResumeAnalysis:
        """Analyze a document through injected ports."""
        self._require_consent(consent_granted)
        if self._parser is None:
            raise InvalidUploadError("Document uploads are not configured in this deployment.")
        text = self._parser.extract_text(content, filename)
        return self.analyze_text(text, consent_granted=True)

    def analyze_text(self, resume_text: str, *, consent_granted: bool = False) -> ResumeAnalysis:
        """Validate and analyze pasted resume text."""
        self._require_consent(consent_granted)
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
        analysis = self._ai.analyze(normalized_text)
        self._validate_evidence(analysis, normalized_text)
        return analysis

    @staticmethod
    def _require_consent(consent_granted: bool) -> None:
        if not consent_granted:
            raise ConsentRequiredError("Consent is required before resume processing.")

    @staticmethod
    def _validate_evidence(analysis: ResumeAnalysis, resume_text: str) -> None:
        normalized_resume = " ".join(resume_text.casefold().split())
        for skill in [*analysis.technical_skills, *analysis.soft_skills]:
            for evidence in skill.evidence:
                normalized_excerpt = " ".join(evidence.excerpt.casefold().split())
                if normalized_excerpt not in normalized_resume:
                    raise AIContractError(
                        "The analysis contained evidence that was not found in the resume."
                    )
