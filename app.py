"""Streamlit composition root for the AI Resume Analyzer."""

import streamlit as st
from resume_analyzer.application.services.resume_analysis import ResumeAnalysisService

from resume_analyzer.application.errors import ConfigurationError
from resume_analyzer.composition import build_analysis_service
from resume_analyzer.config import Settings
from resume_analyzer.presentation.pages.upload import render_upload_page


st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon=":material/description:",
    layout="wide",
)


@st.cache_resource(show_spinner=False)
def get_analysis_service(api_key: str | None, model: str) -> ResumeAnalysisService | None:
    """Build and cache one provider-backed service per configuration."""
    settings = Settings(openai_api_key=api_key, openai_model=model)
    try:
        return build_analysis_service(settings)
    except ConfigurationError:
        return None


settings = Settings()
service = get_analysis_service(settings.openai_api_key, settings.openai_model)
render_upload_page(service)
