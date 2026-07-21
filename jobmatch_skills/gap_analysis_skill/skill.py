"""Gap analysis skill entry point."""

from typing import Any

from langchain_core.tools import tool

from jobmatch_skills.gap_analysis_skill.schema import GapAnalysisSkillInput
from services.gap_service import analyze_resume_gap_dict


def run(
    jd: dict[str, Any],
    resume: dict[str, Any],
    match_result: dict[str, Any],
) -> dict[str, Any]:
    """Analyze resume gaps based on JD, resume, and match result."""
    skill_input = GapAnalysisSkillInput(
        jd=jd,
        resume=resume,
        match_result=match_result,
    )
    return analyze_resume_gap_dict(
        skill_input.jd,
        skill_input.resume,
        skill_input.match_result,
    )


def run_with_input(skill_input: GapAnalysisSkillInput | dict[str, Any]) -> dict[str, Any]:
    """Run the skill with a Pydantic input object or a plain dictionary."""
    if isinstance(skill_input, dict):
        skill_input = GapAnalysisSkillInput.model_validate(skill_input)
    return run(skill_input.jd, skill_input.resume, skill_input.match_result)


@tool("gap_analysis_tool", args_schema=GapAnalysisSkillInput)
def gap_analysis_tool(jd: dict, resume: dict, match_result: dict) -> dict[str, Any]:
    """Analyze resume gaps based on JD, resume, and match result."""
    return run(jd, resume, match_result)
