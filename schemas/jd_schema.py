"""Job description structured schema."""

from typing import Literal

from pydantic import BaseModel, Field


class SalaryRange(BaseModel):
    """Salary information extracted from a job description."""

    raw_text: str = Field(default="", description="Original salary expression, such as 15k-25k.")
    min_salary: int | None = Field(default=None, description="Minimum salary number if available.")
    max_salary: int | None = Field(default=None, description="Maximum salary number if available.")
    salary_unit: str = Field(default="", description="Salary unit, such as CNY/month or CNY/year.")


class JobDescription(BaseModel):
    """Structured information extracted from a job description."""

    title: str = Field(default="", description="Job title, such as AI application developer.")
    company_name: str = Field(default="", description="Company name if mentioned in the JD.")
    location: str = Field(default="", description="Work location, such as Beijing or Shanghai.")
    employment_type: str = Field(default="", description="Employment type, such as internship or full-time.")
    seniority_level: Literal["intern", "junior", "mid", "senior", "unknown"] = Field(
        default="unknown",
        description="Seniority level inferred from experience requirements.",
    )
    salary: SalaryRange = Field(default_factory=SalaryRange)
    responsibilities: list[str] = Field(
        default_factory=list,
        description="Main work responsibilities described in the JD.",
    )
    required_skills: list[str] = Field(
        default_factory=list,
        description="Must-have technical skills, tools, frameworks, and abilities.",
    )
    preferred_skills: list[str] = Field(
        default_factory=list,
        description="Nice-to-have skills or bonus requirements.",
    )
    experience_requirements: list[str] = Field(
        default_factory=list,
        description="Experience requirements, including years and project experience.",
    )
    education_requirements: list[str] = Field(
        default_factory=list,
        description="Education, major, degree, or school requirements.",
    )
    keywords: list[str] = Field(
        default_factory=list,
        description="Important keywords useful for resume matching.",
    )
    summary: str = Field(default="", description="Brief summary of the job description.")
    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Extraction confidence from 0 to 1.",
    )
