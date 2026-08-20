"""OpenAI adapter; provider-specific code must not leak into the domain."""

import logging

from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI

from resume_analyzer.application.errors import AIContractError, AIProviderError
from resume_analyzer.domain.ports import AIAnalysisPort
from resume_analyzer.infrastructure.ai.prompts import SYSTEM_PROMPT, build_user_prompt
from resume_analyzer.infrastructure.ai.schemas import ResumeAnalysis

logger = logging.getLogger(__name__)


class OpenAIAnalysisClient(AIAnalysisPort):
    """Implement AIAnalysisPort with bounded retries and schema validation."""

    def __init__(self, client: OpenAI, model: str, max_output_tokens: int = 3000) -> None:
        self._client = client
        self._model = model
        self._max_output_tokens = max_output_tokens

    def analyze(self, resume_text: str) -> ResumeAnalysis:
        """Analyze text using the configured OpenAI client."""
        try:
            response = self._client.chat.completions.parse(
                model=self._model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": build_user_prompt(resume_text)},
                ],
                response_format=ResumeAnalysis,
                temperature=0.2,
                max_completion_tokens=self._max_output_tokens,
            )
        except (APIConnectionError, APITimeoutError, APIStatusError) as error:
            logger.exception("OpenAI analysis request failed")
            raise AIProviderError("The AI service is temporarily unavailable.") from error
        except Exception as error:
            logger.exception("Unexpected OpenAI adapter failure")
            raise AIProviderError("The AI service could not analyze this resume.") from error

        if not response.choices:
            logger.error("OpenAI returned no choices")
            raise AIContractError("The AI response did not contain an analysis.")

        parsed = response.choices[0].message.parsed
        if parsed is None:
            logger.error("OpenAI returned no parseable analysis")
            raise AIContractError("The AI response did not match the analysis contract.")
        return parsed
