"""Resume structured schema."""

from pydantic import BaseModel, Field


class ContactInfo(BaseModel):
    """Basic candidate contact information."""

    email: str = Field(default="", description="Candidate email if mentioned.")
    phone: str = Field(default="", description="Candidate phone number if mentioned.")
    location: str = Field(default="", description="Candidate current city or target city.")


class EducationExperience(BaseModel):
    """Education experience in a resume."""

    school: str = Field(default="", description="School or university name.")
    degree: str = Field(default="", description="Degree, such as bachelor or master.")
    major: str = Field(default="", description="Major or research direction.")
    start_date: str = Field(default="", description="Start date if mentioned.")
    end_date: str = Field(default="", description="End date if mentioned.")
    highlights: list[str] = Field(default_factory=list, description="Courses, awards, or GPA.")


class ProjectExperience(BaseModel):
    """Project experience in a resume."""

    name: str = Field(default="", description="Project name.")
    role: str = Field(default="", description="Candidate role in the project.")
    tech_stack: list[str] = Field(default_factory=list, description="Technologies used.")
    description: str = Field(default="", description="Brief project description.")
    achievements: list[str] = Field(default_factory=list, description="Measurable outcomes.")


class WorkExperience(BaseModel):
    """Internship or work experience."""

    company: str = Field(default="", description="Company name.")
    position: str = Field(default="", description="Position title.")
    start_date: str = Field(default="", description="Start date if mentioned.")
    end_date: str = Field(default="", description="End date if mentioned.")
    responsibilities: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)


class ResumeProfile(BaseModel):
    """Structured information extracted from a resume."""

    name: str = Field(default="", description="Candidate name if mentioned.")
    target_position: str = Field(default="", description="Target position if mentioned.")
    contact: ContactInfo = Field(default_factory=ContactInfo)
    education: list[EducationExperience] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list, description="Technical and professional skills.")
    projects: list[ProjectExperience] = Field(default_factory=list)
    work_experience: list[WorkExperience] = Field(default_factory=list)
    certificates: list[str] = Field(default_factory=list)
    awards: list[str] = Field(default_factory=list)
    self_summary: str = Field(default="", description="Brief self introduction or profile summary.")
    keywords: list[str] = Field(default_factory=list, description="Important keywords for JD matching.")
    strengths: list[str] = Field(default_factory=list, description="Candidate strengths inferred from resume.")
    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Extraction confidence from 0 to 1.",
    )
