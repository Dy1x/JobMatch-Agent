"""Input schema for the gap analysis skill."""

from pydantic import BaseModel, Field


class GapAnalysisSkillInput(BaseModel):
    """Input data required by the gap analysis skill."""

    jd: dict = Field(description="Structured JobDescription dictionary.")
    resume: dict = Field(description="Structured ResumeProfile dictionary.")
    match_result: dict = Field(description="Structured MatchResult dictionary.")
