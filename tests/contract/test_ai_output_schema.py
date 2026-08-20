"""AI response contract tests."""

import pytest
from pydantic import ValidationError

from resume_analyzer.infrastructure.ai.schemas import (
	ExperienceAssessment,
	ResumeAnalysis,
)


def test_analysis_schema_has_required_output_sections() -> None:
	analysis = ResumeAnalysis(
		summary="Profile",
		experience_assessment=ExperienceAssessment(
			level="Professional",
			assessment="Solid experience.",
		),
	)

	assert analysis.technical_skills == []
	assert analysis.resume_improvements == []


def test_analysis_schema_rejects_unknown_fields() -> None:
	with pytest.raises(ValidationError):
		ResumeAnalysis(
			summary="Profile",
			experience_assessment={
				"level": "Professional",
				"assessment": "Solid experience.",
			},
			fabricated_score=99,
		)
