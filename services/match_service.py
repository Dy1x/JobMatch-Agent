"""Resume and JD matching service."""

from chains.match_score_chain import score_match
from services.gap_service import analyze_resume_gap
from schemas.gap_schema import GapAnalysisResult
from schemas.jd_schema import JobDescription
from schemas.match_schema import MatchResult
from schemas.resume_schema import ResumeProfile


def match_resume_to_jd(
    jd: JobDescription | dict,
    resume: ResumeProfile | dict,
) -> MatchResult:
    """Run resume-JD matching and return a structured result."""
    return score_match(jd, resume)


def match_resume_to_jd_dict(
    jd: JobDescription | dict,
    resume: ResumeProfile | dict,
) -> dict:
    """Run resume-JD matching and return a plain dictionary for API/UI responses."""
    return match_resume_to_jd(jd, resume).model_dump()


def match_and_analyze_gap(
    jd: JobDescription | dict,
    resume: ResumeProfile | dict,
) -> tuple[MatchResult, GapAnalysisResult]:
    """Run match scoring and then gap analysis."""
    match_result = match_resume_to_jd(jd, resume)
    gap_result = analyze_resume_gap(jd, resume, match_result)
    return match_result, gap_result


def match_and_analyze_gap_dict(
    jd: JobDescription | dict,
    resume: ResumeProfile | dict,
) -> dict:
    """Run match scoring and gap analysis for API/UI responses."""
    match_result, gap_result = match_and_analyze_gap(jd, resume)
    return {
        "match": match_result.model_dump(),
        "gap_analysis": gap_result.model_dump(),
    }
