"""Input schema for the resume rewrite skill."""

from pydantic import BaseModel, Field


class ResumeRewriteSkillInput(BaseModel):
    """Input data required by the resume rewrite skill."""

    jd: dict = Field(description="Structured JobDescription dictionary.")
    resume: dict = Field(description="Structured ResumeProfile dictionary.")
    match_result: dict = Field(description="Structured MatchResult dictionary.")
    gap_analysis: dict = Field(description="Structured GapAnalysisResult dictionary.")
