"""Application service tests with fake parser and AI ports."""

import pytest

from resume_analyzer.application.errors import InvalidUploadError
from resume_analyzer.application.services.resume_analysis import ResumeAnalysisService
from resume_analyzer.infrastructure.ai.schemas import (
	ExperienceAssessment,
	ResumeAnalysis,
)


class FakeAI:
	"""Deterministic AI port for application tests."""

	def analyze(self, resume_text: str) -> ResumeAnalysis:
		assert resume_text == "A" * 50
		return ResumeAnalysis(
			summary="A concise profile.",
			experience_assessment=ExperienceAssessment(
				level="Entry level",
				assessment="Early-career profile.",
			),
		)


def test_analyze_text_validates_and_delegates() -> None:
	result = ResumeAnalysisService(FakeAI()).analyze_text("A" * 50)

	assert result.summary == "A concise profile."


def test_analyze_text_rejects_short_input() -> None:
	with pytest.raises(InvalidUploadError):
		ResumeAnalysisService(FakeAI()).analyze_text("too short")
