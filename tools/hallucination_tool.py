"""LangChain tool for resume rewrite hallucination checking."""

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from services.hallucination_service import check_rewrite_hallucination_dict


class HallucinationCheckToolInput(BaseModel):
    """Input schema for hallucination checking tool."""

    resume: dict = Field(description="Structured ResumeProfile dictionary.")
    rewrite_result: dict = Field(description="Structured ResumeRewriteResult dictionary.")


@tool("hallucination_check_tool", args_schema=HallucinationCheckToolInput)
def hallucination_check_tool(
    resume: dict,
    rewrite_result: dict,
) -> dict:
    """Check whether resume rewrite output contains unsupported claims."""
    return check_rewrite_hallucination_dict(resume, rewrite_result, use_llm=True)
