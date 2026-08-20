from resume_analyzer.domain.policies import missing_skills


def test_missing_skills_is_case_insensitive() -> None:
    assert missing_skills(["Python", "SQL"], ["python", "Docker"]) == {"Docker"}
