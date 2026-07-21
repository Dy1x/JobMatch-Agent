"""Report generation skill entry point."""

from typing import Any

from langchain_core.tools import tool

from jobmatch_skills.report_generation_skill.schema import ReportGenerationSkillInput
from services.report_service import build_markdown_report


def run(
    jd: dict[str, Any],
    resume: dict[str, Any],
    match_result: dict[str, Any],
    gap_analysis: dict[str, Any],
    rewrite_result: dict[str, Any],
    hallucination_check: dict[str, Any] | None = None,
) -> dict[str, str]:
    """Generate a complete markdown report from structured analysis results."""
    skill_input = ReportGenerationSkillInput(
        jd=jd,
        resume=resume,
        match_result=match_result,
        gap_analysis=gap_analysis,
        rewrite_result=rewrite_result,
        hallucination_check=hallucination_check,
    )
    report = build_markdown_report(
        skill_input.jd,
        skill_input.resume,
        skill_input.match_result,
        skill_input.gap_analysis,
        skill_input.rewrite_result,
        skill_input.hallucination_check,
    )
    return {"report": report}


def run_with_input(skill_input: ReportGenerationSkillInput | dict[str, Any]) -> dict[str, str]:
    """Run the skill with a Pydantic input object or a plain dictionary."""
    if isinstance(skill_input, dict):
        skill_input = ReportGenerationSkillInput.model_validate(skill_input)
    return run(
        skill_input.jd,
        skill_input.resume,
        skill_input.match_result,
        skill_input.gap_analysis,
        skill_input.rewrite_result,
        skill_input.hallucination_check,
    )


@tool("report_generation_tool", args_schema=ReportGenerationSkillInput)
def report_generation_tool(
    jd: dict,
    resume: dict,
    match_result: dict,
    gap_analysis: dict,
    rewrite_result: dict,
    hallucination_check: dict | None = None,
) -> dict[str, str]:
    """Generate a complete markdown report from structured analysis results."""
    return run(jd, resume, match_result, gap_analysis, rewrite_result, hallucination_check)
