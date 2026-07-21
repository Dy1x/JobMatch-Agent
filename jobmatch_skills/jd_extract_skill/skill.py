"""JD extraction skill entry point.

This skill is a thin wrapper around the existing JD parsing service.
"""

from typing import Any

from langchain_core.tools import tool

from jobmatch_skills.jd_extract_skill.schema import JDExtractSkillInput
from services.jd_service import parse_jd_to_dict


def run(jd_text: str) -> dict[str, Any]:
    """Extract structured JD information from raw JD text."""
    skill_input = JDExtractSkillInput(jd_text=jd_text)
    return parse_jd_to_dict(skill_input.jd_text)


def run_with_input(skill_input: JDExtractSkillInput | dict[str, Any]) -> dict[str, Any]:
    """Run the skill with a Pydantic input object or a plain dictionary."""
    if isinstance(skill_input, dict):
        skill_input = JDExtractSkillInput.model_validate(skill_input)

    return run(skill_input.jd_text)


@tool("jd_extract_tool", args_schema=JDExtractSkillInput)
def jd_extract_tool(jd_text: str) -> dict[str, Any]:
    """Extract structured job description information from raw JD text."""
    return run(jd_text)
