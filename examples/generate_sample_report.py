"""Generate a sample markdown report for local preview."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from schemas.gap_schema import ActionPlanItem, GapAnalysisResult, SkillGap
from schemas.jd_schema import JobDescription, SalaryRange
from schemas.match_schema import MatchResult, ScoreBreakdown
from schemas.resume_schema import ProjectExperience, ResumeProfile
from schemas.rewrite_schema import (
    ResumeRewriteResult,
    RewrittenProjectSection,
    RewrittenSkillSection,
    RewrittenSummarySection,
)
from services.report_service import build_markdown_report


def main() -> None:
    """Generate reports/sample_report.md."""
    jd = JobDescription(
        title="AI应用开发实习生",
        location="北京",
        employment_type="实习",
        seniority_level="intern",
        salary=SalaryRange(raw_text="15k-25k"),
        required_skills=["Python", "LangChain", "RAG", "FastAPI", "Git", "Linux"],
        preferred_skills=["大模型应用经验"],
        education_requirements=["本科及以上"],
    )
    resume = ResumeProfile(
        name="张三",
        target_position="AI应用开发实习生",
        skills=["Python", "LangChain", "RAG", "FastAPI"],
        projects=[
            ProjectExperience(
                name="智能问答RAG系统",
                description="负责文档解析、向量检索和问答链路搭建。",
            )
        ],
    )
    match = MatchResult(
        overall_score=75,
        score_breakdown=ScoreBreakdown(
            skill_score=80,
            project_score=70,
            experience_score=50,
            education_score=90,
            keyword_score=80,
        ),
        matched_skills=["Python", "LangChain", "RAG", "FastAPI"],
        missing_skills=["Git", "Linux"],
        summary="整体匹配较好，但需要补充工程基础和Agent经验。",
        confidence=0.85,
    )
    gap = GapAnalysisResult(
        main_gaps=["缺少Git和Linux技能", "Agent相关项目经验不足"],
        skill_gaps=[
            SkillGap(
                skill="Git",
                priority="high",
                resume_status="技能列表未体现",
                improvement_action="如确实掌握，在技能和项目中补充Git使用场景。",
            )
        ],
        action_plan=[
            ActionPlanItem(
                step="补充项目技术细节",
                expected_impact="提升项目匹配度",
                difficulty="medium",
            )
        ],
        interview_risks=["可能被问Agent实现细节"],
        summary="需要强化工程基础和Agent相关表达。",
        confidence=0.85,
    )
    rewrite = ResumeRewriteResult(
        skill_section=RewrittenSkillSection(
            original_skills=["Python", "LangChain", "RAG", "FastAPI"],
            suggested_skills=["Python", "LangChain", "RAG", "FastAPI", "Git", "Linux"],
            added_keywords=["Git", "Linux"],
        ),
        project_sections=[
            RewrittenProjectSection(
                project_name="智能问答RAG系统",
                original_description="负责文档解析、向量检索和问答链路搭建。",
                rewritten_description="基于LangChain和FastAPI构建RAG智能问答系统，实现文档解析、向量检索和问答链路搭建。",
                improvement_reason="突出JD中的RAG、LangChain、FastAPI关键词。",
                honesty_check="未添加原简历没有的指标或经历。",
            )
        ],
        summary_section=RewrittenSummarySection(
            rewritten_summary="具备RAG项目经验，熟悉Python、LangChain和FastAPI的大模型应用开发。",
        ),
        do_not_overstate=["不要声称有完整Agent项目经验，除非简历中确实有对应实现。"],
        summary="建议优先补充工程基础和Agent相关表达。",
        confidence=0.85,
    )

    report = build_markdown_report(jd, resume, match, gap, rewrite)
    output_path = PROJECT_ROOT / "reports" / "sample_report.md"
    with output_path.open("w", encoding="utf-8") as file:
        file.write(report)


if __name__ == "__main__":
    main()
