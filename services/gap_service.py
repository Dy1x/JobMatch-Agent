"""Gap analysis service."""

from chains.gap_analysis_chain import analyze_gap
from schemas.gap_schema import GapAnalysisResult
from schemas.jd_schema import JobDescription
from schemas.match_schema import MatchResult
from schemas.resume_schema import ResumeProfile


def analyze_resume_gap(
    jd: JobDescription | dict,
    resume: ResumeProfile | dict,
    match_result: MatchResult | dict,
) -> GapAnalysisResult:
    """Analyze resume gaps against a JD and match result."""
    return analyze_gap(jd, resume, match_result)


def analyze_resume_gap_dict(
    jd: JobDescription | dict,
    resume: ResumeProfile | dict,
    match_result: MatchResult | dict,
) -> dict:
    """Analyze resume gaps and return a plain dictionary for API/UI responses."""
    return analyze_resume_gap(jd, resume, match_result).model_dump()
