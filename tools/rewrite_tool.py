"""LangChain tool for resume rewriting."""

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from services.rewrite_service import rewrite_resume_for_jd_dict


class ResumeRewriteToolInput(BaseModel):
    """Input schema for resume rewrite tool."""

    jd: dict = Field(description="Structured JobDescription dictionary.")
    resume: dict = Field(description="Structured ResumeProfile dictionary.")
    match_result: dict = Field(description="Structured MatchResult dictionary.")
    gap_analysis: dict = Field(description="Structured GapAnalysisResult dictionary.")


@tool("resume_rewrite_tool", args_schema=ResumeRewriteToolInput)
def resume_rewrite_tool(
    jd: dict,
    resume: dict,
    match_result: dict,
    gap_analysis: dict,
) -> dict:
    """Rewrite resume sections according to JD, match result, and gap analysis."""
    return rewrite_resume_for_jd_dict(jd, resume, match_result, gap_analysis)
