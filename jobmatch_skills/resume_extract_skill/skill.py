"""Resume extraction skill entry points."""

from typing import Any

from langchain_core.tools import tool

from jobmatch_skills.resume_extract_skill.schema import (
    ResumeFileExtractSkillInput,
    ResumeTextExtractSkillInput,
)
from services.resume_service import parse_resume_file_to_dict, parse_resume_text_to_dict


def run_text(resume_text: str) -> dict[str, Any]:
    """Extract structured resume information from raw resume text."""
    skill_input = ResumeTextExtractSkillInput(resume_text=resume_text)
    return parse_resume_text_to_dict(skill_input.resume_text)


def run_file(file_path: str) -> dict[str, Any]:
    """Extract structured resume information from a local resume file."""
    skill_input = ResumeFileExtractSkillInput(file_path=file_path)
    return parse_resume_file_to_dict(skill_input.file_path)


@tool("resume_text_extract_tool", args_schema=ResumeTextExtractSkillInput)
def resume_text_extract_tool(resume_text: str) -> dict[str, Any]:
    """Extract structured resume information from raw resume text."""
    return run_text(resume_text)


@tool("resume_file_extract_tool", args_schema=ResumeFileExtractSkillInput)
def resume_file_extract_tool(file_path: str) -> dict[str, Any]:
    """Extract structured resume information from a local resume file."""
    return run_file(file_path)
