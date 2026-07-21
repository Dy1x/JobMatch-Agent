"""Resume rewrite service."""

from chains.rewrite_chain import rewrite_resume
from schemas.gap_schema import GapAnalysisResult
from schemas.jd_schema import JobDescription
from schemas.match_schema import MatchResult
from schemas.resume_schema import ResumeProfile
from schemas.rewrite_schema import ResumeRewriteResult


def rewrite_resume_for_jd(
    jd: JobDescription | dict,
    resume: ResumeProfile | dict,
    match_result: MatchResult | dict,
    gap_analysis: GapAnalysisResult | dict,
) -> ResumeRewriteResult:
    """Rewrite resume content based on JD, match result, and gap analysis."""
    return rewrite_resume(jd, resume, match_result, gap_analysis)


def rewrite_resume_for_jd_dict(
    jd: JobDescription | dict,
    resume: ResumeProfile | dict,
    match_result: MatchResult | dict,
    gap_analysis: GapAnalysisResult | dict,
) -> dict:
    """Rewrite resume content and return a plain dictionary for API/UI responses."""
    return rewrite_resume_for_jd(jd, resume, match_result, gap_analysis).model_dump()
