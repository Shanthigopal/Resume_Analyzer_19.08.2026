"""Mocked OpenAI adapter failure and schema tests."""

from types import SimpleNamespace

import pytest

from resume_analyzer.application.errors import AIContractError
from resume_analyzer.infrastructure.ai.openai_client import OpenAIAnalysisClient


class EmptyResponseClient:
	chat = SimpleNamespace(
		completions=SimpleNamespace(
			parse=lambda **kwargs: SimpleNamespace(choices=[]),
		)
	)


def test_empty_provider_response_is_a_contract_error() -> None:
	with pytest.raises(AIContractError):
		OpenAIAnalysisClient(EmptyResponseClient(), "gpt-4o-mini").analyze("A" * 50)
