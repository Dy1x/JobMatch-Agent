"""Resume rewrite schema."""

from pydantic import BaseModel, Field


class RewrittenSkillSection(BaseModel):
    """Optimized skill section for a resume."""

    original_skills: list[str] = Field(default_factory=list, description="Original resume skills.")
    suggested_skills: list[str] = Field(default_factory=list, description="Optimized skill list.")
    added_keywords: list[str] = Field(default_factory=list, description="Keywords added from the JD.")
    caution_notes: list[str] = Field(
        default_factory=list,
        description="Notes about skills that should not be added unless truly mastered.",
    )


class RewrittenProjectSection(BaseModel):
    """Optimized project description."""

    project_name: str = Field(default="", description="Project name.")
    original_description: str = Field(default="", description="Original project description.")
    rewritten_description: str = Field(default="", description="JD-oriented rewritten description.")
    highlighted_keywords: list[str] = Field(default_factory=list)
    improvement_reason: str = Field(default="", description="Why this rewrite improves matching.")
    honesty_check: str = Field(
        default="",
        description="Whether the rewrite stays within the original resume facts.",
    )


class RewrittenSummarySection(BaseModel):
    """Optimized self summary section."""

    original_summary: str = Field(default="", description="Original resume summary.")
    rewritten_summary: str = Field(default="", description="JD-oriented rewritten summary.")
    improvement_reason: str = Field(default="", description="Why this summary is better.")


class ResumeRewriteResult(BaseModel):
    """Structured resume rewrite result."""

    skill_section: RewrittenSkillSection = Field(default_factory=RewrittenSkillSection)
    project_sections: list[RewrittenProjectSection] = Field(default_factory=list)
    summary_section: RewrittenSummarySection = Field(default_factory=RewrittenSummarySection)
    rewrite_priorities: list[str] = Field(default_factory=list)
    do_not_overstate: list[str] = Field(
        default_factory=list,
        description="Things the candidate should not exaggerate or claim without evidence.",
    )
    final_advice: list[str] = Field(default_factory=list)
    summary: str = Field(default="", description="Short final rewrite conclusion.")
    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Rewrite confidence from 0 to 1.",
    )
