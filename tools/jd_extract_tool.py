"""LangChain tool for JD extraction."""

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from services.jd_service import parse_jd_to_dict


class JDExtractToolInput(BaseModel):
    """Input schema for JD extraction tool."""

    jd_text: str = Field(description="Raw job description text.")


@tool("jd_extract_tool", args_schema=JDExtractToolInput)
def jd_extract_tool(jd_text: str) -> dict:
    """Extract structured job description information from raw JD text."""
    return parse_jd_to_dict(jd_text)
