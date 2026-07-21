"""Reusable LangChain tools for JobMatch Agent."""

from tools.gap_analysis_tool import gap_analysis_tool
from tools.hallucination_tool import hallucination_check_tool
from tools.jd_extract_tool import jd_extract_tool
from tools.match_score_tool import match_score_tool
from tools.report_generation_tool import report_generation_tool
from tools.resume_extract_tool import resume_file_extract_tool, resume_text_extract_tool
from tools.rewrite_tool import resume_rewrite_tool


JOBMATCH_TOOLS = [
    jd_extract_tool,
    resume_text_extract_tool,
    resume_file_extract_tool,
    match_score_tool,
    gap_analysis_tool,
    resume_rewrite_tool,
    hallucination_check_tool,
    report_generation_tool,
]


def get_jobmatch_tools() -> list:
    """Return all tools used by the future JobMatch agent."""
    return JOBMATCH_TOOLS
