"""Markdown report generation service."""

from collections.abc import Iterable

from schemas.gap_schema import GapAnalysisResult
from schemas.hallucination_schema import HallucinationCheckResult
from schemas.jd_schema import JobDescription
from schemas.match_schema import MatchResult
from schemas.resume_schema import ResumeProfile
from schemas.rewrite_schema import ResumeRewriteResult


def _normalize_jd(jd: JobDescription | dict) -> JobDescription:
    """Normalize JD input to a JobDescription object."""
    if isinstance(jd, JobDescription):
        return jd
    return JobDescription.model_validate(jd)


def _normalize_resume(resume: ResumeProfile | dict) -> ResumeProfile:
    """Normalize resume input to a ResumeProfile object."""
    if isinstance(resume, ResumeProfile):
        return resume
    return ResumeProfile.model_validate(resume)


def _normalize_match(match_result: MatchResult | dict) -> MatchResult:
    """Normalize match input to a MatchResult object."""
    if isinstance(match_result, MatchResult):
        return match_result
    return MatchResult.model_validate(match_result)


def _normalize_gap(gap_analysis: GapAnalysisResult | dict) -> GapAnalysisResult:
    """Normalize gap analysis input to a GapAnalysisResult object."""
    if isinstance(gap_analysis, GapAnalysisResult):
        return gap_analysis
    return GapAnalysisResult.model_validate(gap_analysis)


def _normalize_rewrite(rewrite_result: ResumeRewriteResult | dict) -> ResumeRewriteResult:
    """Normalize rewrite input to a ResumeRewriteResult object."""
    if isinstance(rewrite_result, ResumeRewriteResult):
        return rewrite_result
    return ResumeRewriteResult.model_validate(rewrite_result)


def _normalize_hallucination_check(
    hallucination_check: HallucinationCheckResult | dict | None,
) -> HallucinationCheckResult | None:
    """Normalize hallucination check input when provided."""
    if hallucination_check is None:
        return None
    if isinstance(hallucination_check, HallucinationCheckResult):
        return hallucination_check
    return HallucinationCheckResult.model_validate(hallucination_check)


def _join_items(items: Iterable[str], empty: str = "暂无") -> str:
    """Join list items into a readable markdown inline string."""
    values = [item for item in items if item]
    return "、".join(values) if values else empty


def _bullet_list(items: Iterable[str], empty: str = "暂无") -> str:
    """Render a markdown bullet list."""
    values = [item for item in items if item]
    if not values:
        return f"- {empty}"
    return "\n".join(f"- {item}" for item in values)


def _score_bar(score: int) -> str:
    """Render a simple text score bar."""
    filled = max(0, min(10, round(score / 10)))
    return "[" + "#" * filled + "-" * (10 - filled) + f"] {score}/100"


def build_markdown_report(
    jd: JobDescription | dict,
    resume: ResumeProfile | dict,
    match_result: MatchResult | dict,
    gap_analysis: GapAnalysisResult | dict,
    rewrite_result: ResumeRewriteResult | dict,
    hallucination_check: HallucinationCheckResult | dict | None = None,
) -> str:
    """Build a full markdown report from all structured results."""
    jd_obj = _normalize_jd(jd)
    resume_obj = _normalize_resume(resume)
    match_obj = _normalize_match(match_result)
    gap_obj = _normalize_gap(gap_analysis)
    rewrite_obj = _normalize_rewrite(rewrite_result)
    hallucination_obj = _normalize_hallucination_check(hallucination_check)

    lines: list[str] = [
        "# JobMatch Agent 分析报告",
        "",
        "## 1. 岗位信息摘要",
        "",
        f"- 岗位名称：{jd_obj.title or '暂无'}",
        f"- 公司名称：{jd_obj.company_name or '暂无'}",
        f"- 工作地点：{jd_obj.location or '暂无'}",
        f"- 工作类型：{jd_obj.employment_type or '暂无'}",
        f"- 岗位级别：{jd_obj.seniority_level}",
        f"- 薪资范围：{jd_obj.salary.raw_text or '暂无'}",
        f"- 必备技能：{_join_items(jd_obj.required_skills)}",
        f"- 加分技能：{_join_items(jd_obj.preferred_skills)}",
        f"- 学历要求：{_join_items(jd_obj.education_requirements)}",
        "",
        "## 2. 简历信息摘要",
        "",
        f"- 候选人：{resume_obj.name or '暂无'}",
        f"- 目标岗位：{resume_obj.target_position or '暂无'}",
        f"- 技能栈：{_join_items(resume_obj.skills)}",
        f"- 项目数量：{len(resume_obj.projects)}",
        f"- 实习/工作经历数量：{len(resume_obj.work_experience)}",
        "",
        "## 3. 匹配评分",
        "",
        f"- 总体匹配度：{_score_bar(match_obj.overall_score)}",
        f"- 技能匹配：{match_obj.score_breakdown.skill_score}/100",
        f"- 项目相关度：{match_obj.score_breakdown.project_score}/100",
        f"- 经历匹配：{match_obj.score_breakdown.experience_score}/100",
        f"- 学历匹配：{match_obj.score_breakdown.education_score}/100",
        f"- 关键词覆盖：{match_obj.score_breakdown.keyword_score}/100",
        "",
        "### 已匹配技能",
        "",
        _bullet_list(match_obj.matched_skills),
        "",
        "### 缺失技能",
        "",
        _bullet_list(match_obj.missing_skills),
        "",
        "### 评分依据",
        "",
    ]

    if match_obj.evidence:
        for evidence in match_obj.evidence:
            lines.append(
                f"- JD 要求：{evidence.jd_requirement or '暂无'}；"
                f"简历证据：{evidence.resume_evidence or '暂无'}；"
                f"判断：{evidence.judgment or '暂无'}"
            )
    else:
        lines.append("- 暂无")

    lines.extend(
        [
            "",
            "## 4. 差距分析",
            "",
            "### 主要差距",
            "",
            _bullet_list(gap_obj.main_gaps),
            "",
            "### 技能缺口",
            "",
        ]
    )

    if gap_obj.skill_gaps:
        for gap in gap_obj.skill_gaps:
            lines.append(
                f"- {gap.skill or '未知技能'}：优先级 {gap.priority or '暂无'}；"
                f"当前状态：{gap.resume_status or '暂无'}；"
                f"改进动作：{gap.improvement_action or '暂无'}"
            )
    else:
        lines.append("- 暂无")

    lines.extend(["", "### 项目描述问题", ""])
    if gap_obj.project_gaps:
        for gap in gap_obj.project_gaps:
            lines.append(
                f"- {gap.project_name or '未命名项目'}：{gap.gap or '暂无'}；"
                f"改写重点：{gap.rewrite_focus or '暂无'}"
            )
    else:
        lines.append("- 暂无")

    lines.extend(
        [
            "",
            "### 面试风险",
            "",
            _bullet_list(gap_obj.interview_risks),
            "",
            "## 5. 简历优化改写",
            "",
            "### 技能模块建议",
            "",
            f"- 原技能：{_join_items(rewrite_obj.skill_section.original_skills)}",
            f"- 建议技能：{_join_items(rewrite_obj.skill_section.suggested_skills)}",
            f"- 新增关键词：{_join_items(rewrite_obj.skill_section.added_keywords)}",
            "",
            "### 不建议夸大的内容",
            "",
            _bullet_list(rewrite_obj.do_not_overstate),
            "",
            "### 项目描述改写",
            "",
        ]
    )

    if rewrite_obj.project_sections:
        for project in rewrite_obj.project_sections:
            lines.extend(
                [
                    f"#### {project.project_name or '未命名项目'}",
                    "",
                    f"- 原描述：{project.original_description or '暂无'}",
                    f"- 改写后：{project.rewritten_description or '暂无'}",
                    f"- 改写原因：{project.improvement_reason or '暂无'}",
                    f"- 诚实性检查：{project.honesty_check or '暂无'}",
                    "",
                ]
            )
    else:
        lines.append("- 暂无")

    lines.extend(
        [
            "### 自我总结改写",
            "",
            f"- 改写后：{rewrite_obj.summary_section.rewritten_summary or '暂无'}",
            f"- 改写原因：{rewrite_obj.summary_section.improvement_reason or '暂无'}",
            "",
            "## 6. 行动计划",
            "",
        ]
    )

    if gap_obj.action_plan:
        for index, item in enumerate(gap_obj.action_plan, start=1):
            lines.append(
                f"{index}. {item.step or '暂无'}；"
                f"预期影响：{item.expected_impact or '暂无'}；"
                f"难度：{item.difficulty or '暂无'}"
            )
    else:
        lines.append("1. 暂无")

    lines.extend(
        [
            "",
            "## 7. 总结",
            "",
            f"- 匹配总结：{match_obj.summary or '暂无'}",
            f"- 差距总结：{gap_obj.summary or '暂无'}",
            f"- 改写总结：{rewrite_obj.summary or '暂无'}",
            f"- 报告置信度：匹配 {match_obj.confidence:.2f} / 差距 {gap_obj.confidence:.2f} / 改写 {rewrite_obj.confidence:.2f}",
            "",
        ]
    )

    lines.extend(["", "## 8. Hallucination Guard", ""])
    if hallucination_obj is None:
        lines.append("- Not checked.")
    else:
        lines.extend(
            [
                f"- Safe to use: {'Yes' if hallucination_obj.safe_to_use else 'No'}",
                f"- Has risk: {'Yes' if hallucination_obj.has_risk else 'No'}",
                f"- Summary: {hallucination_obj.summary or 'None'}",
                "",
                "### Risk Items",
                "",
            ]
        )
        if hallucination_obj.risk_items:
            for item in hallucination_obj.risk_items:
                lines.append(
                    f"- [{item.severity}] {item.risk_type}: {item.rewritten_claim or 'None'}; "
                    f"reason: {item.reason or 'None'}; fix: {item.suggested_fix or 'None'}"
                )
        else:
            lines.append("- None")

    return "\n".join(lines)


def build_report(result: dict) -> str:
    """Backward-compatible helper for older callers."""
    return f"# Job Match Report\n\n```text\n{result}\n```\n"
