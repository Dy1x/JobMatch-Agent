"""LangChain tool for resume-JD match scoring."""

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from services.match_service import match_resume_to_jd_dict


class MatchScoreToolInput(BaseModel):
    """Input schema for match scoring tool."""

    jd: dict = Field(description="Structured JobDescription dictionary.")
    resume: dict = Field(description="Structured ResumeProfile dictionary.")


@tool("match_score_tool", args_schema=MatchScoreToolInput)
def match_score_tool(jd: dict, resume: dict) -> dict:
    """Score how well a structured resume matches a structured JD."""
    return match_resume_to_jd_dict(jd, resume)
