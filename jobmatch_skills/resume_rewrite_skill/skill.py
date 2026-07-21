"""Resume rewrite skill entry point."""

from typing import Any

from langchain_core.tools import tool

from jobmatch_skills.resume_rewrite_skill.schema import ResumeRewriteSkillInput
from services.rewrite_service import rewrite_resume_for_jd_dict


def run(
    jd: dict[str, Any],
    resume: dict[str, Any],
    match_result: dict[str, Any],
    gap_analysis: dict[str, Any],
) -> dict[str, Any]:
    """Rewrite resume sections according to JD, match result, and gap analysis."""
    skill_input = ResumeRewriteSkillInput(
        jd=jd,
        resume=resume,
        match_result=match_result,
        gap_analysis=gap_analysis,
    )
    return rewrite_resume_for_jd_dict(
        skill_input.jd,
        skill_input.resume,
        skill_input.match_result,
        skill_input.gap_analysis,
    )


def run_with_input(skill_input: ResumeRewriteSkillInput | dict[str, Any]) -> dict[str, Any]:
    """Run the skill with a Pydantic input object or a plain dictionary."""
    if isinstance(skill_input, dict):
        skill_input = ResumeRewriteSkillInput.model_validate(skill_input)
    return run(
        skill_input.jd,
        skill_input.resume,
        skill_input.match_result,
        skill_input.gap_analysis,
    )


@tool("resume_rewrite_tool", args_schema=ResumeRewriteSkillInput)
def resume_rewrite_tool(
    jd: dict,
    resume: dict,
    match_result: dict,
    gap_analysis: dict,
) -> dict[str, Any]:
    """Rewrite resume sections according to JD, match result, and gap analysis."""
    return run(jd, resume, match_result, gap_analysis)
