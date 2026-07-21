"""Input schema for the JD extraction skill."""

from pydantic import BaseModel, Field


class JDExtractSkillInput(BaseModel):
    """Input data required by the JD extraction skill."""

    jd_text: str = Field(
        min_length=1,
        description="Raw job description text.",
    )