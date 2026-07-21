"""Match scoring skill entry point."""

from typing import Any

from langchain_core.tools import tool

from jobmatch_skills.match_score_skill.schema import MatchScoreSkillInput
from services.match_service import match_resume_to_jd_dict


def run(jd: dict[str, Any], resume: dict[str, Any]) -> dict[str, Any]:
    """Score how well a structured resume matches a structured JD."""
    skill_input = MatchScoreSkillInput(jd=jd, resume=resume)
    return match_resume_to_jd_dict(skill_input.jd, skill_input.resume)


def run_with_input(skill_input: MatchScoreSkillInput | dict[str, Any]) -> dict[str, Any]:
    """Run the skill with a Pydantic input object or a plain dictionary."""
    if isinstance(skill_input, dict):
        skill_input = MatchScoreSkillInput.model_validate(skill_input)
    return run(skill_input.jd, skill_input.resume)


@tool("match_score_tool", args_schema=MatchScoreSkillInput)
def match_score_tool(jd: dict, resume: dict) -> dict[str, Any]:
    """Score how well a structured resume matches a structured JD."""
    return run(jd, resume)
