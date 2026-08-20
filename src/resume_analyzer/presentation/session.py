"""Small, typed helpers for Streamlit session state."""

from typing import Any

import streamlit as st

from resume_analyzer.infrastructure.ai.schemas import ResumeAnalysis

ANALYSIS_KEY = "analysis"


def clear_analysis() -> None:
	"""Remove a result that no longer belongs to the current input."""
	st.session_state.pop(ANALYSIS_KEY, None)


def store_analysis(analysis: ResumeAnalysis) -> None:
	"""Store the validated analysis result for the current Streamlit session."""
	st.session_state[ANALYSIS_KEY] = analysis


def get_analysis() -> ResumeAnalysis | None:
	"""Return only a validated analysis value from session state."""
	value: Any = st.session_state.get(ANALYSIS_KEY)
	return value if isinstance(value, ResumeAnalysis) else None
