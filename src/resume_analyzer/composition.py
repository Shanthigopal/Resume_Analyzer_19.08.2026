"""Composition root: construct concrete adapters and application services here."""

from openai import OpenAI

from resume_analyzer.application.errors import ConfigurationError
from resume_analyzer.application.services.resume_analysis import ResumeAnalysisService
from resume_analyzer.config import Settings
from resume_analyzer.infrastructure.ai.openai_client import OpenAIAnalysisClient


def build_analysis_service(settings: Settings) -> ResumeAnalysisService:
    """Build the resume analysis use case from validated runtime settings."""
    if not settings.openai_api_key:
        raise ConfigurationError("OPENAI_API_KEY is not configured.")
    client = OpenAI(api_key=settings.openai_api_key, timeout=60.0, max_retries=0)
    ai_client = OpenAIAnalysisClient(client, settings.openai_model)
    return ResumeAnalysisService(ai_client)
