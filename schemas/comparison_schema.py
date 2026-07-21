"""Multi-job comparison schema."""

from pydantic import BaseModel, Field


class JobRecommendation(BaseModel):
    """Recommendation summary for multi-job matching."""

    best_job_title: str = Field(default="", description="Best matched job title.")
    best_score: int = Field(default=0, ge=0, le=100, description="Best overall score.")
    ranking_score: int = Field(default=0, ge=0, le=100, description="Final ranking score.")
    reason: str = Field(default="", description="LLM-generated recommendation reason.")
    apply_strategy: str = Field(default="", description="Concrete application strategy.")
    risk_warning: str = Field(default="", description="Main risk to prepare before applying.")


class JobComparisonSummary(BaseModel):
    """One row in a multi-job comparison table."""

    rank: int = Field(default=0, ge=0)
    input_index: int = Field(default=0, ge=0)
    job_title: str = Field(default="")
    overall_score: int = Field(default=0, ge=0, le=100)
    ranking_score: int = Field(default=0, ge=0, le=100)
    skill_score: int = Field(default=0, ge=0, le=100)
    project_score: int = Field(default=0, ge=0, le=100)
    keyword_score: int = Field(default=0, ge=0, le=100)
    matched_skill_count: int = Field(default=0, ge=0)
    missing_skill_count: int = Field(default=0, ge=0)
    interview_risk_count: int = Field(default=0, ge=0)
    rewrite_priority_count: int = Field(default=0, ge=0)
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    ranking_reason: str = Field(default="", description="Rule-based ranking reason.")
