"""Input schema for the match scoring skill."""

from pydantic import BaseModel, Field


class MatchScoreSkillInput(BaseModel):
    """Input data required by the match scoring skill."""

    jd: dict = Field(description="Structured JobDescription dictionary.")
    resume: dict = Field(description="Structured ResumeProfile dictionary.")
