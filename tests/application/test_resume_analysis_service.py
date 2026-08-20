"""Application service tests with fake parser and AI ports."""

import pytest

from resume_analyzer.application.errors import (
	AIContractError,
	ConsentRequiredError,
	InvalidUploadError,
)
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
	result = ResumeAnalysisService(FakeAI()).analyze_text("A" * 50, consent_granted=True)

	assert result.summary == "A concise profile."


def test_analyze_text_rejects_short_input() -> None:
	with pytest.raises(InvalidUploadError):
		ResumeAnalysisService(FakeAI()).analyze_text("too short", consent_granted=True)


def test_analyze_text_requires_consent() -> None:
	with pytest.raises(ConsentRequiredError):
		ResumeAnalysisService(FakeAI()).analyze_text("A" * 50)


class UnsupportedEvidenceAI:
	def analyze(self, resume_text: str) -> ResumeAnalysis:
		return ResumeAnalysis(
			summary=resume_text,
			experience_assessment=ExperienceAssessment(
				level="Entry level",
				assessment="Early-career profile.",
			),
			technical_skills=[
				{
					"name": "Python",
					"evidence": [
						{
							"excerpt": "Not in resume",
							"section": "Skills",
							"confidence": "high",
						}
					],
				}
			],
		)


def test_analyze_text_rejects_evidence_not_found_in_resume() -> None:
	with pytest.raises(AIContractError):
		ResumeAnalysisService(UnsupportedEvidenceAI()).analyze_text(
			"A" * 50,
			consent_granted=True,
		)
