"""Strict boundary schemas for provider output."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class EvidenceItem(BaseModel):
    """Resume evidence supporting an AI-generated insight."""

    model_config = ConfigDict(extra="forbid")

    excerpt: str = Field(min_length=1, max_length=500)
    section: str = Field(min_length=1, max_length=100)
    confidence: Literal["high", "medium", "low"]
    inferred: bool = False


class SkillItem(BaseModel):
    """A skill with source evidence."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=100)
    evidence: list[EvidenceItem] = Field(default_factory=list, max_length=5)


class ExperienceAssessment(BaseModel):
    """Structured assessment of the resume's experience evidence."""

    model_config = ConfigDict(extra="forbid")

    level: str = Field(min_length=1, max_length=100)
    assessment: str = Field(min_length=1, max_length=2000)
    strengths: list[str] = Field(default_factory=list, max_length=10)
    gaps: list[str] = Field(default_factory=list, max_length=10)


class JobRecommendation(BaseModel):
    """Explainable job-role recommendation."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=150)
    fit_reason: str = Field(min_length=1, max_length=1000)
    matching_skills: list[str] = Field(default_factory=list, max_length=15)
    missing_skills: list[str] = Field(default_factory=list, max_length=15)


class LearningSuggestion(BaseModel):
    """Actionable learning suggestion for a skill gap."""

    model_config = ConfigDict(extra="forbid")

    skill: str = Field(min_length=1, max_length=100)
    action: str = Field(min_length=1, max_length=1000)
    priority: Literal["high", "medium", "low"]


class ResumeImprovement(BaseModel):
    """Evidence-based improvement recommendation."""

    model_config = ConfigDict(extra="forbid")

    category: Literal["content", "structure", "clarity", "formatting", "targeting"]
    issue: str = Field(min_length=1, max_length=500)
    recommendation: str = Field(min_length=1, max_length=1000)
    priority: Literal["high", "medium", "low"]


class AIAnalysisResponse(BaseModel):
    """Complete, validated response accepted from the AI adapter."""

    model_config = ConfigDict(extra="forbid")

    summary: str = Field(min_length=1, max_length=2000)
    technical_skills: list[SkillItem] = Field(default_factory=list, max_length=30)
    soft_skills: list[SkillItem] = Field(default_factory=list, max_length=20)
    experience_assessment: ExperienceAssessment
    job_recommendations: list[JobRecommendation] = Field(default_factory=list, max_length=10)
    missing_skills: list[str] = Field(default_factory=list, max_length=30)
    learning_suggestions: list[LearningSuggestion] = Field(default_factory=list, max_length=20)
    resume_improvements: list[ResumeImprovement] = Field(default_factory=list, max_length=20)


ResumeAnalysis = AIAnalysisResponse
