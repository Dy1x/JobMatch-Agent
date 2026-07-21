"""Skill matching utility."""


def match_skills(required_skills: list[str], resume_skills: list[str]) -> dict:
    """Match required skills against resume skills."""
    required = {skill.lower() for skill in required_skills}
    resume = {skill.lower() for skill in resume_skills}
    matched = sorted(required & resume)
    missing = sorted(required - resume)
    return {"matched": matched, "missing": missing}

