"""LangChain tools for resume extraction."""

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from services.resume_service import parse_resume_file_to_dict, parse_resume_text_to_dict


class ResumeTextExtractToolInput(BaseModel):
    """Input schema for resume text extraction tool."""

    resume_text: str = Field(description="Raw resume text.")


class ResumeFileExtractToolInput(BaseModel):
    """Input schema for resume file extraction tool."""

    file_path: str = Field(description="Local resume file path. Supports .txt, .md, and .pdf.")


@tool("resume_text_extract_tool", args_schema=ResumeTextExtractToolInput)
def resume_text_extract_tool(resume_text: str) -> dict:
    """Extract structured resume information from raw resume text."""
    return parse_resume_text_to_dict(resume_text)


@tool("resume_file_extract_tool", args_schema=ResumeFileExtractToolInput)
def resume_file_extract_tool(file_path: str) -> dict:
    """Extract structured resume information from a local resume file."""
    return parse_resume_file_to_dict(file_path)
