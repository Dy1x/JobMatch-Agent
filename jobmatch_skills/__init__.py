"""Reusable business skills for JobMatch Agent."""

from jobmatch_skills.gap_analysis_skill import gap_analysis_tool
from jobmatch_skills.hallucination_check_skill import hallucination_check_tool
from jobmatch_skills.jd_extract_skill import jd_extract_tool
from jobmatch_skills.match_score_skill import match_score_tool
from jobmatch_skills.multi_job_rank_skill import multi_job_rank_tool
from jobmatch_skills.report_generation_skill import report_generation_tool
from jobmatch_skills.resume_extract_skill import (
    resume_file_extract_tool,
    resume_text_extract_tool,
)
from jobmatch_skills.resume_rewrite_skill import resume_rewrite_tool


JOBMATCH_SKILL_TOOLS = [
    jd_extract_tool,
    resume_text_extract_tool,
    resume_file_extract_tool,
    match_score_tool,
    gap_analysis_tool,
    resume_rewrite_tool,
    hallucination_check_tool,
    report_generation_tool,
    multi_job_rank_tool,
]


__all__ = [
    "JOBMATCH_SKILL_TOOLS",
    "gap_analysis_tool",
    "hallucination_check_tool",
    "jd_extract_tool",
    "match_score_tool",
    "multi_job_rank_tool",
    "report_generation_tool",
    "resume_file_extract_tool",
    "resume_rewrite_tool",
    "resume_text_extract_tool",
]
