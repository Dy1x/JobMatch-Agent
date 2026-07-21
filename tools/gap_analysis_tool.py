"""LangChain tool for resume gap analysis."""

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from services.gap_service import analyze_resume_gap_dict


class GapAnalysisToolInput(BaseModel):
    """Input schema for gap analysis tool."""

    jd: dict = Field(description="Structured JobDescription dictionary.")
    resume: dict = Field(description="Structured ResumeProfile dictionary.")
    match_result: dict = Field(description="Structured MatchResult dictionary.")


@tool("gap_analysis_tool", args_schema=GapAnalysisToolInput)
def gap_analysis_tool(jd: dict, resume: dict, match_result: dict) -> dict:
    """Analyze resume gaps based on JD, resume, and match result."""
    return analyze_resume_gap_dict(jd, resume, match_result)
