"""Input schema for the hallucination check skill."""

from pydantic import BaseModel, Field


class HallucinationCheckSkillInput(BaseModel):
    """Input data required by the hallucination check skill."""

    resume: dict = Field(description="Structured ResumeProfile dictionary.")
    rewrite_result: dict = Field(description="Structured ResumeRewriteResult dictionary.")
