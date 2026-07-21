"""Input schemas for the resume extraction skill."""

from pydantic import BaseModel, Field


class ResumeTextExtractSkillInput(BaseModel):
    """Input data required to extract a resume from raw text."""

    resume_text: str = Field(
        min_length=1,
        description="Raw resume text.",
    )


class ResumeFileExtractSkillInput(BaseModel):
    """Input data required to extract a resume from a local file."""

    file_path: str = Field(
        min_length=1,
        description="Local resume file path. Supports .txt, .md, and .pdf.",
    )
