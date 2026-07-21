"""LangChain tool for markdown report generation."""

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from services.report_service import build_markdown_report


class ReportGenerationToolInput(BaseModel):
    """Input schema for report generation tool."""

    jd: dict = Field(description="Structured JobDescription dictionary.")
    resume: dict = Field(description="Structured ResumeProfile dictionary.")
    match_result: dict = Field(description="Structured MatchResult dictionary.")
    gap_analysis: dict = Field(description="Structured GapAnalysisResult dictionary.")
    rewrite_result: dict = Field(description="Structured ResumeRewriteResult dictionary.")
    hallucination_check: dict | None = Field(
        default=None,
        description="Optional HallucinationCheckResult dictionary.",
    )


@tool("report_generation_tool", args_schema=ReportGenerationToolInput)
def report_generation_tool(
    jd: dict,
    resume: dict,
    match_result: dict,
    gap_analysis: dict,
    rewrite_result: dict,
    hallucination_check: dict | None = None,
) -> dict:
    """Generate a complete markdown report from all structured analysis results."""
    report = build_markdown_report(
        jd,
        resume,
        match_result,
        gap_analysis,
        rewrite_result,
        hallucination_check,
    )
    return {"report": report}
