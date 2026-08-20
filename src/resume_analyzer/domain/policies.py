"""Deterministic business policies."""

from collections.abc import Iterable


def missing_skills(candidate_skills: Iterable[str], required_skills: Iterable[str]) -> set[str]:
    """Return role skills not evidenced by the candidate profile."""
    observed = {skill.casefold().strip() for skill in candidate_skills}
    return {skill for skill in required_skills if skill.casefold().strip() not in observed}
