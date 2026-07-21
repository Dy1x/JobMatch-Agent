"""Gap analysis schema."""

from pydantic import BaseModel, Field


class SkillGap(BaseModel):
    """A missing or weak skill compared with the JD."""

    skill: str = Field(default="", description="Missing or weak skill name.")
    jd_evidence: str = Field(default="", description="Where this skill appears in the JD.")
    resume_status: str = Field(default="", description="How the resume currently covers this skill.")
    priority: str = Field(default="", description="Priority level: high, medium, or low.")
    improvement_action: str = Field(default="", description="Concrete action to improve this gap.")


class ProjectGap(BaseModel):
    """A project description weakness compared with the JD."""

    project_name: str = Field(default="", description="Resume project name if available.")
    gap: str = Field(default="", description="What is weak or missing in the project description.")
    jd_alignment: str = Field(default="", description="How the project should align with the JD.")
    rewrite_focus: str = Field(default="", description="What should be emphasized when rewriting.")


class KeywordGap(BaseModel):
    """A missing keyword useful for resume matching."""

    keyword: str = Field(default="", description="Keyword from the JD.")
    reason: str = Field(default="", description="Why this keyword matters.")
    suggested_location: str = Field(default="", description="Where to add it in the resume.")


class ActionPlanItem(BaseModel):
    """One actionable improvement step."""

    step: str = Field(default="", description="Concrete improvement step.")
    expected_impact: str = Field(default="", description="Expected improvement after this step.")
    difficulty: str = Field(default="", description="Difficulty level: easy, medium, or hard.")


class GapAnalysisResult(BaseModel):
    """Detailed gap analysis result for resume optimization."""

    main_gaps: list[str] = Field(default_factory=list, description="Most important gaps.")
    skill_gaps: list[SkillGap] = Field(default_factory=list)
    project_gaps: list[ProjectGap] = Field(default_factory=list)
    keyword_gaps: list[KeywordGap] = Field(default_factory=list)
    resume_rewrite_priorities: list[str] = Field(
        default_factory=list,
        description="Resume sections that should be rewritten first.",
    )
    action_plan: list[ActionPlanItem] = Field(default_factory=list)
    interview_risks: list[str] = Field(
        default_factory=list,
        description="Possible interview questions or risks caused by the gaps.",
    )
    summary: str = Field(default="", description="Short final gap analysis conclusion.")
    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Analysis confidence from 0 to 1.",
    )
