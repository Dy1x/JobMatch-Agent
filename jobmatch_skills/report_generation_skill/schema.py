"""Input schema for the report generation skill."""

from pydantic import BaseModel, Field


class ReportGenerationSkillInput(BaseModel):
    """Input data required by the report generation skill."""

    jd: dict = Field(description="Structured JobDescription dictionary.")
    resume: dict = Field(description="Structured ResumeProfile dictionary.")
    match_result: dict = Field(description="Structured MatchResult dictionary.")
    gap_analysis: dict = Field(description="Structured GapAnalysisResult dictionary.")
    rewrite_result: dict = Field(description="Structured ResumeRewriteResult dictionary.")
    hallucination_check: dict | None = Field(
        default=None,
        description="Optional HallucinationCheckResult dictionary.",
    )
