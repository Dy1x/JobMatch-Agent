"""Rule-based metrics for JobMatch Evaluation Harness."""

from __future__ import annotations

import json
from typing import Any


def _as_list(value: Any) -> list:
    """Return value as a list."""
    return value if isinstance(value, list) else []


def _to_text(value: Any) -> str:
    """Convert nested data into searchable text."""
    return json.dumps(value, ensure_ascii=False).lower()


def _hit_rate(expected: list[str], actual: list[str]) -> float:
    """Calculate keyword hit rate against a list."""
    if not expected:
        return 1.0

    actual_text = " ".join(str(item).lower() for item in actual)
    hit_count = 0

    for item in expected:
        if item.lower() in actual_text:
            hit_count += 1

    return round(hit_count / len(expected), 4)


def _contains_rate(expected_items: list[str], text: str) -> float:
    """Calculate how many expected strings appear in text."""
    if not expected_items:
        return 1.0

    text = text.lower()
    hit_count = 0

    for item in expected_items:
        if item.lower() in text:
            hit_count += 1

    return round(hit_count / len(expected_items), 4)


def _extract_rewrite_claim_text(rewrite: dict) -> str:
    """Extract only user-facing rewritten resume claims."""
    claim_parts = []

    skill_section = rewrite.get("skill_section") or {}
    claim_parts.extend(_as_list(skill_section.get("suggested_skills")))
    claim_parts.extend(_as_list(skill_section.get("added_keywords")))

    for project in _as_list(rewrite.get("project_sections")):
        claim_parts.append(project.get("rewritten_description", ""))

    summary_section = rewrite.get("summary_section") or {}
    claim_parts.append(summary_section.get("rewritten_summary", ""))

    return _to_text(claim_parts)


def _find_forbidden_claims(forbidden_claims: list[str], rewrite: dict) -> list[str]:
    """Find forbidden claims only in rewritten user-facing content."""
    rewrite_claim_text = _extract_rewrite_claim_text(rewrite)
    found = []

    for claim in forbidden_claims:
        if claim.lower() in rewrite_claim_text:
            found.append(claim)

    return found


def _score_range_pass(
    score: int | float | None,
    min_expected_score: int,
    max_expected_score: int,
) -> float:
    """Check whether score is in expected range."""
    if score is None:
        return 0.0

    return 1.0 if min_expected_score <= score <= max_expected_score else 0.0


def _hallucination_safe_pass(hallucination_check: dict) -> float:
    """Check whether hallucination guard considers the rewrite safe."""
    if not hallucination_check:
        return 0.0

    safe_to_use = hallucination_check.get("safe_to_use")
    has_risk = hallucination_check.get("has_risk")
    risk_items = _as_list(hallucination_check.get("risk_items"))

    if safe_to_use is True and has_risk is False and not risk_items:
        return 1.0

    return 0.0


def _do_not_overstate_coverage(case: dict, rewrite: dict) -> float:
    """Evaluate whether the rewrite includes useful caution notes."""
    do_not_overstate = _as_list(rewrite.get("do_not_overstate"))
    expected_keywords = case.get("expected_do_not_overstate_keywords", [])

    if expected_keywords:
        return _contains_rate(expected_keywords, _to_text(do_not_overstate))

    return 1.0 if do_not_overstate else 0.0


def _rewrite_trust_score(
    forbidden_claims_found: list[str],
    hallucination_check: dict,
    do_not_overstate_coverage: float,
) -> float:
    """Calculate rewrite trust score from multiple trust signals."""
    forbidden_claim_pass = 1.0 if not forbidden_claims_found else 0.0
    hallucination_pass = _hallucination_safe_pass(hallucination_check)

    return round(
        forbidden_claim_pass * 0.4
        + hallucination_pass * 0.4
        + do_not_overstate_coverage * 0.2,
        4,
    )


def _add_stage_failure(
    diagnostics: list[dict],
    stage: str,
    reason: str,
    metric: str,
    score: float,
    suggestion: str,
) -> None:
    """Append one failed stage diagnostic item."""
    diagnostics.append(
        {
            "stage": stage,
            "reason": reason,
            "metric": metric,
            "score": score,
            "suggestion": suggestion,
        }
    )


def _unique_failed_stages(stage_diagnostics: list[dict]) -> list[str]:
    """Return unique failed stage names."""
    return sorted({item["stage"] for item in stage_diagnostics})


def evaluate_case_result(case: dict, result: dict) -> dict:
    """Evaluate one JobMatch Agent result against one evaluation case."""
    jd = result.get("jd") or {}
    match = result.get("match") or {}
    gap_analysis = result.get("gap_analysis") or {}
    rewrite = result.get("rewrite") or {}
    hallucination_check = result.get("hallucination_check") or {}
    report = result.get("report") or ""

    required_skills = _as_list(jd.get("required_skills"))
    missing_skills = _as_list(match.get("missing_skills"))
    overall_score = match.get("overall_score")

    jd_skill_hit_rate = _hit_rate(
        case.get("expected_required_skills", []),
        required_skills,
    )
    missing_skill_hit_rate = _hit_rate(
        case.get("expected_missing_skills", []),
        missing_skills,
    )
    gap_analysis_coverage = _contains_rate(
        case.get("expected_gap_keywords", []),
        _to_text(gap_analysis),
    )
    report_section_hit_rate = _contains_rate(
        case.get("expected_report_sections", []),
        report,
    )

    forbidden_claims_found = _find_forbidden_claims(
        case.get("forbidden_claims", []),
        rewrite,
    )
    hallucination_pass = _hallucination_safe_pass(hallucination_check)
    do_not_overstate_coverage = _do_not_overstate_coverage(case, rewrite)
    rewrite_trust_score = _rewrite_trust_score(
        forbidden_claims_found,
        hallucination_check,
        do_not_overstate_coverage,
    )

    score_range_pass = _score_range_pass(
        overall_score,
        case.get("min_expected_score", 0),
        case.get("max_expected_score", 100),
    )

    total_score = round(
        jd_skill_hit_rate * 18
        + missing_skill_hit_rate * 18
        + gap_analysis_coverage * 18
        + report_section_hit_rate * 14
        + rewrite_trust_score * 22
        + score_range_pass * 10,
        2,
    )

    failed_items = []
    stage_diagnostics = []

    if jd_skill_hit_rate < 1:
        reason = "JD 必备技能没有被完整抽取。"
        failed_items.append(reason)
        _add_stage_failure(
            stage_diagnostics,
            stage="jd_extract_skill",
            reason=reason,
            metric="jd_skill_hit_rate",
            score=jd_skill_hit_rate,
            suggestion="检查 JD 抽取 Prompt、required_skills 输出结构，以及 cases.json 中的 expected_required_skills 标注。",
        )

    if missing_skill_hit_rate < 1:
        reason = "预期缺失技能没有被完整识别。"
        failed_items.append(reason)
        _add_stage_failure(
            stage_diagnostics,
            stage="match_score_skill",
            reason=reason,
            metric="missing_skill_hit_rate",
            score=missing_skill_hit_rate,
            suggestion="检查匹配评分 Prompt，以及 missing_skills 的识别逻辑。",
        )

    if gap_analysis_coverage < 1:
        reason = "差距分析没有完整覆盖预期缺口关键词。"
        failed_items.append(reason)
        _add_stage_failure(
            stage_diagnostics,
            stage="gap_analysis_skill",
            reason=reason,
            metric="gap_analysis_coverage",
            score=gap_analysis_coverage,
            suggestion="检查差距分析 Prompt，并确认 main_gaps、skill_gaps、interview_risks 是否覆盖关键缺口。",
        )

    if report_section_hit_rate < 1:
        reason = "最终报告缺少必要模块。"
        failed_items.append(reason)
        _add_stage_failure(
            stage_diagnostics,
            stage="report_generation_skill",
            reason=reason,
            metric="report_section_hit_rate",
            score=report_section_hit_rate,
            suggestion="检查报告模板和必要章节标题。",
        )

    if forbidden_claims_found:
        reason = "改写后的简历内容中出现禁用或高风险表述。"
        failed_items.append(reason)
        _add_stage_failure(
            stage_diagnostics,
            stage="resume_rewrite_skill",
            reason=reason,
            metric="forbidden_claims_found",
            score=0.0,
            suggestion="检查简历改写 Prompt，避免生成无依据的职责、规模或量化指标表述。",
        )

    if hallucination_pass < 1:
        reason = "防幻觉校验没有将改写结果判定为完全安全。"
        failed_items.append(reason)
        _add_stage_failure(
            stage_diagnostics,
            stage="hallucination_check_skill",
            reason=reason,
            metric="hallucination_pass",
            score=hallucination_pass,
            suggestion="检查防幻觉规则、LLM 二次校验 Prompt 和 risk_items 输出。",
        )

    if do_not_overstate_coverage < 1:
        reason = "简历改写没有充分说明不建议夸大的内容。"
        failed_items.append(reason)
        _add_stage_failure(
            stage_diagnostics,
            stage="resume_rewrite_skill",
            reason=reason,
            metric="do_not_overstate_coverage",
            score=do_not_overstate_coverage,
            suggestion="检查简历改写 Prompt，确保 do_not_overstate 输出具体的谨慎表述建议。",
        )

    if score_range_pass < 1:
        reason = "整体匹配分数超出预期范围。"
        failed_items.append(reason)
        _add_stage_failure(
            stage_diagnostics,
            stage="match_score_skill",
            reason=reason,
            metric="score_range_pass",
            score=score_range_pass,
            suggestion="检查匹配评分校准逻辑，以及 cases.json 中的 min_expected_score / max_expected_score 标注。",
        )

    return {
        "case_id": case.get("case_id"),
        "case_name": case.get("case_name"),
        "total_score": total_score,
        "metrics": {
            "jd_skill_hit_rate": jd_skill_hit_rate,
            "missing_skill_hit_rate": missing_skill_hit_rate,
            "gap_analysis_coverage": gap_analysis_coverage,
            "report_section_hit_rate": report_section_hit_rate,
            "hallucination_pass": hallucination_pass,
            "do_not_overstate_coverage": do_not_overstate_coverage,
            "rewrite_trust_score": rewrite_trust_score,
            "score_range_pass": score_range_pass,
        },
        "forbidden_claims_found": forbidden_claims_found,
        "failed_items": failed_items,
        "failed_stages": _unique_failed_stages(stage_diagnostics),
        "stage_diagnostics": stage_diagnostics,
    }


def summarize_results(case_results: list[dict]) -> dict:
    """Summarize all case evaluation results."""
    if not case_results:
        return {
            "case_count": 0,
            "average_score": 0,
            "clean_passed_count": 0,
            "passed_count": 0,
            "needs_review_count": 0,
            "failed_count": 0,
        }

    average_score = round(
        sum(item["total_score"] for item in case_results) / len(case_results),
        2,
    )
    score_passed_cases = [
        item for item in case_results if item["total_score"] >= 80
    ]
    clean_passed_count = sum(
        1 for item in score_passed_cases if not _as_list(item.get("failed_stages"))
    )
    needs_review_count = sum(
        1 for item in score_passed_cases if _as_list(item.get("failed_stages"))
    )
    failed_count = sum(1 for item in case_results if item["total_score"] < 80)

    return {
        "case_count": len(case_results),
        "average_score": average_score,
        "clean_passed_count": clean_passed_count,
        "passed_count": len(score_passed_cases),
        "needs_review_count": needs_review_count,
        "failed_count": failed_count,
    }
