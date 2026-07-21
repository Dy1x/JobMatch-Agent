"""Hallucination check skill entry point."""

from typing import Any

from langchain_core.tools import tool

from jobmatch_skills.hallucination_check_skill.schema import (
    HallucinationCheckSkillInput,
)
from services.hallucination_service import check_rewrite_hallucination_dict


def run(
    resume: dict[str, Any],
    rewrite_result: dict[str, Any],
    use_llm: bool = True,
) -> dict[str, Any]:
    """Check whether resume rewrite output contains unsupported claims."""
    skill_input = HallucinationCheckSkillInput(
        resume=resume,
        rewrite_result=rewrite_result,
    )
    return check_rewrite_hallucination_dict(
        skill_input.resume,
        skill_input.rewrite_result,
        use_llm=use_llm,
    )


def run_with_input(
    skill_input: HallucinationCheckSkillInput | dict[str, Any],
    use_llm: bool = True,
) -> dict[str, Any]:
    """Run the skill with a Pydantic input object or a plain dictionary."""
    if isinstance(skill_input, dict):
        skill_input = HallucinationCheckSkillInput.model_validate(skill_input)
    return run(skill_input.resume, skill_input.rewrite_result, use_llm=use_llm)


@tool("hallucination_check_tool", args_schema=HallucinationCheckSkillInput)
def hallucination_check_tool(
    resume: dict,
    rewrite_result: dict,
) -> dict[str, Any]:
    """Check whether resume rewrite output contains unsupported claims."""
    return run(resume, rewrite_result, use_llm=True)
