"""Matching result schema."""

from pydantic import BaseModel, Field


class ScoreBreakdown(BaseModel):
    """Detailed score breakdown for resume-JD matching."""

    skill_score: int = Field(default=0, ge=0, le=100, description="Skill matching score.")
    project_score: int = Field(default=0, ge=0, le=100, description="Project relevance score.")
    experience_score: int = Field(default=0, ge=0, le=100, description="Experience matching score.")
    education_score: int = Field(default=0, ge=0, le=100, description="Education matching score.")
    keyword_score: int = Field(default=0, ge=0, le=100, description="Keyword coverage score.")


class MatchEvidence(BaseModel):
    """Evidence used to explain a matching decision."""

    jd_requirement: str = Field(default="", description="Requirement from the JD.")
    resume_evidence: str = Field(default="", description="Evidence found in the resume.")
    judgment: str = Field(default="", description="Why this evidence matches or does not match.")


class MatchResult(BaseModel):
    """Resume and JD matching result."""

    overall_score: int = Field(default=0, ge=0, le=100, description="Overall matching score.")
    score_breakdown: ScoreBreakdown = Field(default_factory=ScoreBreakdown)
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    partially_matched_skills: list[str] = Field(default_factory=list)
    matched_projects: list[str] = Field(default_factory=list)
    strong_points: list[str] = Field(default_factory=list)
    risk_points: list[str] = Field(default_factory=list)
    evidence: list[MatchEvidence] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)
    summary: str = Field(default="", description="Short final matching conclusion.")
    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Evaluation confidence from 0 to 1.",
    )
