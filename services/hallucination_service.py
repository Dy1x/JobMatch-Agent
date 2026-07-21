"""Service layer for resume rewrite hallucination checks."""

import json
import re

from chains.hallucination_check_chain import check_rewrite_hallucination_with_llm
from schemas.hallucination_schema import HallucinationCheckResult, HallucinationRiskItem
from schemas.resume_schema import ResumeProfile
from schemas.rewrite_schema import ResumeRewriteResult


METRIC_PATTERN = re.compile(r"(\d+(?:\.\d+)?\s*(?:%|percent|k|w|万|次|倍|人|ms|s|秒|分钟|小时))", re.IGNORECASE)
OVERSTATE_TERMS = [
    "主导",
    "负责",
    "独立完成",
    "从0到1",
    "架构设计",
    "lead",
    "led",
    "own",
    "owned",
    "architect",
    "independently",
]


def _normalize_resume(resume: ResumeProfile | dict) -> ResumeProfile:
    """Normalize resume input to a ResumeProfile object."""
    if isinstance(resume, ResumeProfile):
        return resume
    return ResumeProfile.model_validate(resume)


def _normalize_rewrite(rewrite_result: ResumeRewriteResult | dict) -> ResumeRewriteResult:
    """Normalize rewrite input to a ResumeRewriteResult object."""
    if isinstance(rewrite_result, ResumeRewriteResult):
        return rewrite_result
    return ResumeRewriteResult.model_validate(rewrite_result)


def _text_contains(text: str, value: str) -> bool:
    """Case-insensitive containment check."""
    return value.strip().lower() in text.lower()


def _resume_fact_text(resume: ResumeProfile) -> str:
    """Flatten original resume facts into one searchable text."""
    return json.dumps(resume.model_dump(), ensure_ascii=False)


def _rewrite_claim_text(rewrite_result: ResumeRewriteResult) -> str:
    """Flatten rewrite output into one searchable text."""
    return json.dumps(rewrite_result.model_dump(), ensure_ascii=False)


def _resume_skill_set(resume: ResumeProfile) -> set[str]:
    """Collect skills and project tech stacks from the original resume."""
    skills = {item.strip().lower() for item in resume.skills if item.strip()}
    skills.update(item.strip().lower() for item in resume.keywords if item.strip())
    for project in resume.projects:
        skills.update(item.strip().lower() for item in project.tech_stack if item.strip())
    return skills


def _project_names(resume: ResumeProfile) -> set[str]:
    """Collect original project names."""
    return {project.name.strip().lower() for project in resume.projects if project.name.strip()}


def rule_check_rewrite(
    resume: ResumeProfile,
    rewrite_result: ResumeRewriteResult,
) -> list[HallucinationRiskItem]:
    """Run deterministic checks for obvious unsupported claims."""
    risks: list[HallucinationRiskItem] = []
    resume_text = _resume_fact_text(resume)
    rewrite_text = _rewrite_claim_text(rewrite_result)
    original_skills = _resume_skill_set(resume)
    original_projects = _project_names(resume)

    for metric in set(METRIC_PATTERN.findall(rewrite_text)):
        if not _text_contains(resume_text, metric):
            risks.append(
                HallucinationRiskItem(
                    risk_type="unsupported_metric",
                    severity="high",
                    rewritten_claim=metric,
                    reason="The rewritten resume contains a metric that is not present in the original resume.",
                    suggested_fix="Remove the metric or replace it with non-quantified wording unless the candidate can prove it.",
                )
            )

    for skill in rewrite_result.skill_section.suggested_skills:
        normalized = skill.strip().lower()
        if normalized and normalized not in original_skills:
            risks.append(
                HallucinationRiskItem(
                    risk_type="unsupported_skill",
                    severity="medium",
                    rewritten_claim=skill,
                    reason="This suggested skill is not found in the original resume skills, keywords, or project tech stack.",
                    suggested_fix="Move it to caution notes or describe it as a learning target instead of a mastered skill.",
                )
            )

    for project in rewrite_result.project_sections:
        project_name = project.project_name.strip().lower()
        if project_name and original_projects and project_name not in original_projects:
            risks.append(
                HallucinationRiskItem(
                    risk_type="unsupported_experience",
                    severity="high",
                    rewritten_claim=project.project_name,
                    reason="The rewritten project name does not match any project in the original resume.",
                    suggested_fix="Use an original resume project name or ask the candidate to confirm this project.",
                )
            )

        rewritten_description = project.rewritten_description or ""
        for term in OVERSTATE_TERMS:
            if _text_contains(rewritten_description, term) and not _text_contains(resume_text, term):
                risks.append(
                    HallucinationRiskItem(
                        risk_type="overstated_responsibility",
                        severity="medium",
                        rewritten_claim=term,
                        resume_evidence=project.original_description,
                        reason="The rewrite uses a strong ownership verb that is not directly supported by the original resume.",
                        suggested_fix="Use softer wording such as participated in, contributed to, or built modules for.",
                    )
                )

    return risks


def _merge_results(
    rule_risks: list[HallucinationRiskItem],
    llm_result: HallucinationCheckResult | None,
) -> HallucinationCheckResult:
    """Merge deterministic risks with an optional LLM result."""
    llm_risks = llm_result.risk_items if llm_result else []
    all_risks = [*rule_risks, *llm_risks]
    llm_has_risk = llm_result.has_risk if llm_result else False
    has_risk = bool(all_risks) or llm_has_risk
    checked_claims = llm_result.checked_claims if llm_result else []
    summary = llm_result.summary if llm_result else ""
    if not summary:
        summary = (
            "Hallucination risks were found. Review risky claims before using the rewrite."
            if has_risk
            else "No obvious hallucination risk was found by rule checks."
        )
    confidence = llm_result.confidence if llm_result else 0.65
    return HallucinationCheckResult(
        has_risk=has_risk,
        safe_to_use=(not has_risk) and (llm_result.safe_to_use if llm_result else True),
        risk_items=all_risks,
        checked_claims=checked_claims,
        summary=summary,
        confidence=confidence,
    )


def check_rewrite_hallucination(
    resume: ResumeProfile | dict,
    rewrite_result: ResumeRewriteResult | dict,
    use_llm: bool = True,
) -> HallucinationCheckResult:
    """Check whether rewritten resume content introduces unsupported claims."""
    resume_obj = _normalize_resume(resume)
    rewrite_obj = _normalize_rewrite(rewrite_result)
    rule_risks = rule_check_rewrite(resume_obj, rewrite_obj)
    llm_result = check_rewrite_hallucination_with_llm(resume_obj, rewrite_obj) if use_llm else None
    return _merge_results(rule_risks, llm_result)


def check_rewrite_hallucination_dict(
    resume: ResumeProfile | dict,
    rewrite_result: ResumeRewriteResult | dict,
    use_llm: bool = True,
) -> dict:
    """Check rewrite hallucination risks and return a plain dictionary."""
    return check_rewrite_hallucination(resume, rewrite_result, use_llm=use_llm).model_dump()
