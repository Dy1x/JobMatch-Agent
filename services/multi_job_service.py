"""Business service for multi-job ranking and recommendation."""

from typing import Any

from chains.job_recommendation_chain import recommend_best_job
from schemas.comparison_schema import JobComparisonSummary, JobRecommendation


def _as_list(value: Any) -> list:
    """Return value as a list when possible."""
    return value if isinstance(value, list) else []


def _as_int(value: Any) -> int:
    """Return value as an integer score."""
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return round(value)
    return 0


def _clamp_score(value: int) -> int:
    """Clamp a ranking score to 0-100."""
    return max(0, min(100, value))


def calculate_ranking_score(job_result: dict) -> tuple[int, str]:
    """Calculate a deterministic ranking score for one job result."""
    match = job_result.get("match") or {}
    gap = job_result.get("gap_analysis") or {}

    overall_score = _as_int(match.get("overall_score"))
    matched_skill_count = len(_as_list(match.get("matched_skills")))
    missing_skill_count = len(_as_list(match.get("missing_skills")))
    strong_point_count = len(_as_list(match.get("strong_points")))
    risk_point_count = len(_as_list(match.get("risk_points")))
    main_gap_count = len(_as_list(gap.get("main_gaps")))
    interview_risk_count = len(_as_list(gap.get("interview_risks")))
    rewrite_priority_count = len(_as_list(gap.get("resume_rewrite_priorities")))

    bonus = min(matched_skill_count, 10) + min(strong_point_count, 5)
    penalty = (
        missing_skill_count * 3
        + interview_risk_count * 2
        + risk_point_count * 2
        + rewrite_priority_count
        + main_gap_count
    )
    ranking_score = _clamp_score(overall_score + bonus - penalty)
    reason = (
        f"overall={overall_score}, matched_skill_bonus={bonus}, "
        f"missing_skill_penalty={missing_skill_count * 3}, "
        f"interview_risk_penalty={interview_risk_count * 2}, "
        f"other_gap_penalty={risk_point_count * 2 + rewrite_priority_count + main_gap_count}"
    )
    return ranking_score, reason


def rank_job_results(jobs: list[dict]) -> list[dict]:
    """Rank job results by enhanced ranking score."""
    ranked_input = []
    for job in jobs:
        ranking_score, ranking_reason = calculate_ranking_score(job)
        ranked_job = dict(job)
        ranked_job["ranking_score"] = ranking_score
        ranked_job["ranking_reason"] = ranking_reason
        ranked_input.append(ranked_job)

    ranked = sorted(
        ranked_input,
        key=lambda item: (
            item.get("ranking_score") or 0,
            item.get("match", {}).get("overall_score") or 0,
            -len(item.get("match", {}).get("missing_skills") or []),
        ),
        reverse=True,
    )
    for rank, item in enumerate(ranked, start=1):
        item["rank"] = rank
    return ranked


def build_comparison_summary(jobs: list[dict]) -> list[JobComparisonSummary]:
    """Build compact comparison rows from ranked job results."""
    rows = []
    for item in jobs:
        match = item.get("match") or {}
        breakdown = match.get("score_breakdown") or {}
        gap = item.get("gap_analysis") or {}
        jd = item.get("jd") or {}
        matched_skills = _as_list(match.get("matched_skills"))
        missing_skills = _as_list(match.get("missing_skills"))
        rows.append(
            JobComparisonSummary(
                rank=item.get("rank", 0),
                input_index=item.get("input_index", 0),
                job_title=jd.get("title", ""),
                overall_score=_as_int(match.get("overall_score")),
                ranking_score=_as_int(item.get("ranking_score")),
                skill_score=_as_int(breakdown.get("skill_score")),
                project_score=_as_int(breakdown.get("project_score")),
                keyword_score=_as_int(breakdown.get("keyword_score")),
                matched_skill_count=len(matched_skills),
                missing_skill_count=len(missing_skills),
                interview_risk_count=len(_as_list(gap.get("interview_risks"))),
                rewrite_priority_count=len(_as_list(gap.get("resume_rewrite_priorities"))),
                matched_skills=matched_skills,
                missing_skills=missing_skills,
                ranking_reason=item.get("ranking_reason", ""),
            )
        )
    return rows


def _compact_top_job(job: dict) -> dict:
    """Keep only the fields needed by the recommendation LLM."""
    gap = job.get("gap_analysis") or {}
    rewrite = job.get("rewrite") or {}
    return {
        "rank": job.get("rank"),
        "ranking_score": job.get("ranking_score"),
        "ranking_reason": job.get("ranking_reason"),
        "jd": job.get("jd"),
        "match": job.get("match"),
        "main_gaps": gap.get("main_gaps"),
        "interview_risks": gap.get("interview_risks"),
        "rewrite_priorities": gap.get("resume_rewrite_priorities"),
        "rewrite_summary": rewrite.get("summary"),
    }


def build_recommendation(
    comparison: list[JobComparisonSummary],
    ranked_jobs: list[dict],
    use_llm: bool = True,
) -> JobRecommendation:
    """Build the final recommendation, optionally with an LLM explanation."""
    if not comparison:
        return JobRecommendation(reason="No jobs were analyzed.")

    best = comparison[0]
    if use_llm:
        recommendation = recommend_best_job(
            [item.model_dump() for item in comparison],
            _compact_top_job(ranked_jobs[0]),
        )
    else:
        recommendation = JobRecommendation(
            reason=(
                f"{best.job_title or 'Top ranked job'} ranks first with ranking score "
                f"{best.ranking_score}/100 and overall score {best.overall_score}/100."
            ),
            apply_strategy=(
                "Apply to the top ranked job first and emphasize the matched skills "
                "and strongest project evidence."
            ),
            risk_warning="Prepare evidence for the listed missing skills and interview risks.",
        )

    recommendation.best_job_title = best.job_title
    recommendation.best_score = best.overall_score
    recommendation.ranking_score = best.ranking_score
    return recommendation


def build_comparison_report(
    comparison: list[JobComparisonSummary],
    recommendation: JobRecommendation,
) -> str:
    """Build a markdown report for multi-job comparison."""
    lines = [
        "# Multi-Job Ranking Report",
        "",
        "## Recommendation",
        "",
        f"- Best job: {recommendation.best_job_title or 'N/A'}",
        f"- Overall score: {recommendation.best_score}/100",
        f"- Ranking score: {recommendation.ranking_score}/100",
        f"- Reason: {recommendation.reason or 'N/A'}",
        f"- Apply strategy: {recommendation.apply_strategy or 'N/A'}",
        f"- Risk warning: {recommendation.risk_warning or 'N/A'}",
        "",
        "## Ranking",
        "",
        "| Rank | Job | Ranking | Overall | Skill | Project | Keyword | Missing Skills | Interview Risks |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for item in comparison:
        lines.append(
            "| "
            f"{item.rank} | "
            f"{item.job_title or 'Untitled job'} | "
            f"{item.ranking_score} | "
            f"{item.overall_score} | "
            f"{item.skill_score} | "
            f"{item.project_score} | "
            f"{item.keyword_score} | "
            f"{item.missing_skill_count} | "
            f"{item.interview_risk_count} |"
        )

    lines.extend(["", "## Job Details", ""])
    for item in comparison:
        lines.extend(
            [
                f"### {item.rank}. {item.job_title or 'Untitled job'}",
                "",
                f"- Input JD: JD{item.input_index}",
                f"- Ranking score: {item.ranking_score}/100",
                f"- Overall score: {item.overall_score}/100",
                f"- Matched skills: {', '.join(item.matched_skills) or 'None'}",
                f"- Missing skills: {', '.join(item.missing_skills) or 'None'}",
                f"- Ranking reason: {item.ranking_reason or 'N/A'}",
                "",
            ]
        )
    return "\n".join(lines)


def build_multi_job_result(
    jobs: list[dict],
    use_llm_recommendation: bool = True,
) -> dict:
    """Build ranked jobs, comparison rows, recommendation, and report."""
    ranked_jobs = rank_job_results(jobs)
    comparison = build_comparison_summary(ranked_jobs)
    recommendation = build_recommendation(
        comparison,
        ranked_jobs,
        use_llm=use_llm_recommendation,
    )
    return {
        "jobs": ranked_jobs,
        "comparison": [item.model_dump() for item in comparison],
        "recommendation": recommendation.model_dump(),
        "comparison_report": build_comparison_report(comparison, recommendation),
    }
