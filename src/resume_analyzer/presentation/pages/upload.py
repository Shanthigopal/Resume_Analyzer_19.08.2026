"""Resume submission and analysis page."""

import logging

import streamlit as st

from resume_analyzer.application.errors import ApplicationError
from resume_analyzer.application.services.resume_analysis import ResumeAnalysisService
from resume_analyzer.infrastructure.ai.schemas import ResumeAnalysis
from resume_analyzer.presentation.session import clear_analysis, get_analysis, store_analysis

logger = logging.getLogger(__name__)


def _render_skill_group(title: str, skills: list[object]) -> None:
    """Render skills and their evidence without exposing provider internals."""
    st.subheader(title)
    if not skills:
        st.caption("No skills were identified from the submitted text.")
        return
    for skill in skills:
        skill_name = getattr(skill, "name", "Unknown skill")
        st.markdown(f"**{skill_name}**")
        for evidence in getattr(skill, "evidence", []):
            marker = "inferred" if evidence.inferred else "stated"
            st.caption(
                f"{evidence.section} · {evidence.confidence} confidence · {marker}: "
                f"{evidence.excerpt}"
            )


def _render_analysis(analysis: ResumeAnalysis) -> None:
    """Render the complete validated analysis response."""
    st.subheader("Resume summary")
    st.write(analysis.summary)

    overview, skills, opportunities, actions = st.tabs(
        ["Experience assessment", "Skills", "Job fit", "Action plan"]
    )
    with overview:
        assessment = analysis.experience_assessment
        st.markdown(f"**Experience level:** {assessment.level}")
        st.write(assessment.assessment)
        with st.container(border=True):
            st.markdown("**Strengths**")
            for item in assessment.strengths:
                st.markdown(f"- {item}")
            st.markdown("**Gaps in the resume evidence**")
            for item in assessment.gaps:
                st.markdown(f"- {item}")
    with skills:
        _render_skill_group("Technical skills", analysis.technical_skills)
        _render_skill_group("Soft skills", analysis.soft_skills)
        st.subheader("Missing skills")
        if analysis.missing_skills:
            for skill in analysis.missing_skills:
                st.markdown(f"- {skill}")
        else:
            st.caption("No role-specific skill gaps were identified.")
    with opportunities:
        if not analysis.job_recommendations:
            st.caption("No job recommendations were generated.")
        for recommendation in analysis.job_recommendations:
            with st.container(border=True):
                st.markdown(f"**{recommendation.title}**")
                st.write(recommendation.fit_reason)
                st.caption(
                    "Matching skills: "
                    + (", ".join(recommendation.matching_skills) or "None identified")
                )
                st.caption(
                    "Skills not evidenced: "
                    + (", ".join(recommendation.missing_skills) or "None identified")
                )
    with actions:
        st.subheader("Learning suggestions")
        for suggestion in analysis.learning_suggestions:
            st.markdown(f"**{suggestion.skill}** · {suggestion.priority} priority")
            st.write(suggestion.action)
        st.subheader("Resume improvements")
        for improvement in analysis.resume_improvements:
            st.markdown(
                f"**{improvement.category.title()}** · {improvement.priority} priority: "
                f"{improvement.issue}"
            )
            st.write(improvement.recommendation)


def render_upload_page(service: ResumeAnalysisService | None) -> None:
    """Render paste, consent, submit, and result states."""
    st.title("AI Resume Analyzer")
    st.caption("Get evidence-based career guidance from the resume you provide.")

    with st.container(border=True):
        with st.form("resume_analysis_form", clear_on_submit=False):
            resume_text = st.text_area(
                "Resume text",
                height=320,
                placeholder="Paste your resume text here...",
                help="Your resume is sent to the configured AI provider only after you submit.",
            )
            consent = st.checkbox("I consent to processing this resume for analysis.")
            submitted = st.form_submit_button(
                "Analyze resume",
                type="primary",
                icon=":material/analytics:",
                width="stretch",
            )

    if submitted:
        clear_analysis()
        if not consent:
            st.warning("Please provide consent before submitting your resume.")
        elif service is None:
            st.error("Analysis is unavailable until OPENAI_API_KEY is configured in .env.")
        else:
            try:
                with st.status("Analyzing resume...", expanded=False) as status:
                    analysis = service.analyze_text(resume_text, consent_granted=True)
                    store_analysis(analysis)
                    status.update(label="Analysis complete", state="complete")
            except ApplicationError as error:
                logger.warning("Expected analysis failure: %s", type(error).__name__)
                st.error(str(error))
            except Exception:
                logger.exception("Unexpected analysis page failure")
                st.error("We could not analyze this resume. Please try again later.")

    analysis = get_analysis()
    if analysis is not None:
        st.divider()
        _render_analysis(analysis)
