"""Run real JobMatch Agent evaluation cases.

This script reads evaluation/cases.json, runs JobMatchAgent on each case,
calculates rule-based metrics, and saves JSON / Markdown evaluation reports.
"""

from __future__ import annotations

import argparse
import json
import sys
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from agent import build_jobmatch_agent
from evaluation.metrics import evaluate_case_result, summarize_results


EVALUATION_DIR = PROJECT_ROOT / "evaluation"
CASES_PATH = EVALUATION_DIR / "cases.json"
REPORTS_DIR = EVALUATION_DIR / "reports"


def load_cases() -> list[dict[str, Any]]:
    """Load evaluation cases from cases.json."""
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))


def filter_cases(
    cases: list[dict[str, Any]],
    case_id: str | None = None,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    """Filter evaluation cases by case_id or limit."""
    selected_cases = cases

    if case_id:
        selected_cases = [
            case for case in selected_cases if case.get("case_id") == case_id
        ]

    if limit is not None:
        selected_cases = selected_cases[:limit]

    return selected_cases


def run_agent_case(case: dict[str, Any]) -> dict[str, Any]:
    """Run JobMatchAgent for one evaluation case."""
    agent = build_jobmatch_agent(session_id=f"eval-{case['case_id']}")

    return agent.analyze_text_resume(
        jd_text=case["jd_text"],
        resume_text=case["resume_text"],
    )


def build_failed_case_result(case: dict[str, Any], error: Exception) -> dict[str, Any]:
    """Build an evaluation result when the agent fails."""
    return {
        "case_id": case.get("case_id"),
        "case_name": case.get("case_name"),
        "total_score": 0,
        "metrics": {
            "jd_skill_hit_rate": 0,
            "missing_skill_hit_rate": 0,
            "gap_analysis_coverage": 0,
            "report_section_hit_rate": 0,
            "hallucination_pass": 0,
            "do_not_overstate_coverage": 0,
            "rewrite_trust_score": 0,
            "score_range_pass": 0,
        },
        "forbidden_claims_found": [],
        "failed_items": [
            f"Agent 执行失败：{error}",
        ],
        "failed_stages": [
            "agent_execution",
        ],
        "stage_diagnostics": [
            {
                "stage": "agent_execution",
                "reason": f"Agent 执行失败：{error}",
                "metric": "agent_execution",
                "score": 0,
                "suggestion": "检查 API Key、模型响应、服务异常和错误堆栈。",
            }
        ],
    }


def _display_text(text: str | None) -> str:
    """Translate known evaluation messages for markdown display."""
    if not text:
        return ""
    translations = {
        "Agent execution failed": "Agent 执行失败",
        "JD required skills were not fully extracted.": "JD 必备技能没有被完整抽取。",
        "Expected missing skills were not fully identified.": "预期缺失技能没有被完整识别。",
        "Gap analysis did not fully cover expected gap keywords.": "差距分析没有完整覆盖预期缺口关键词。",
        "Report sections were incomplete.": "最终报告缺少必要模块。",
        "Forbidden or risky claims appeared in rewritten resume content.": "改写后的简历内容中出现禁用或高风险表述。",
        "Hallucination guard did not mark the rewrite as fully safe.": "防幻觉校验没有将改写结果判定为完全安全。",
        "Rewrite did not sufficiently explain what should not be overstated.": "简历改写没有充分说明不建议夸大的内容。",
        "Overall score was outside the expected range.": "整体匹配分数超出预期范围。",
        "Check API key, model response, service exception, and traceback.": "检查 API Key、模型响应、服务异常和错误堆栈。",
        "Check JD extraction prompt, required_skills schema, and expected_required_skills labels.": "检查 JD 抽取 Prompt、required_skills 输出结构，以及 cases.json 中的 expected_required_skills 标注。",
        "Check match scoring prompt and missing_skills extraction logic.": "检查匹配评分 Prompt，以及 missing_skills 的识别逻辑。",
        "Check gap analysis prompt and whether main_gaps, skill_gaps, and interview_risks mention key gaps.": "检查差距分析 Prompt，并确认 main_gaps、skill_gaps、interview_risks 是否覆盖关键缺口。",
        "Check report template and required section headings.": "检查报告模板和必要章节标题。",
        "Check rewrite prompt and prevent unsupported ownership, scale, or metric claims.": "检查简历改写 Prompt，避免生成无依据的职责、规模或量化指标表述。",
        "Check hallucination guard rules, LLM check prompt, and risk_items output.": "检查防幻觉规则、LLM 二次校验 Prompt 和 risk_items 输出。",
        "Check rewrite prompt and ensure do_not_overstate contains concrete caution notes.": "检查简历改写 Prompt，确保 do_not_overstate 输出具体的谨慎表述建议。",
        "Check match scoring calibration and min_expected_score / max_expected_score labels.": "检查匹配评分校准逻辑，以及 cases.json 中的 min_expected_score / max_expected_score 标注。",
    }
    return translations.get(text, text)


def build_markdown_report(summary: dict[str, Any], case_results: list[dict[str, Any]]) -> str:
    """Build a readable markdown evaluation report."""
    lines = [
        "# JobMatch 真实评测报告",
        "",
        "## 总览",
        "",
        f"- 样例总数：{summary['case_count']}",
        f"- 平均分：{summary['average_score']}",
        f"- 达标样例数：{summary['passed_count']}（总分 >= 80）",
        f"- 完全通过样例数：{summary.get('clean_passed_count', 0)}",
        f"- 需要复查样例数：{summary.get('needs_review_count', 0)}",
        f"- 未通过样例数：{summary['failed_count']}",
        "",
        "## 样例结果",
        "",
    ]

    for item in case_results:
        metrics = item.get("metrics", {})
        failed_items = item.get("failed_items") or []
        failed_stages = item.get("failed_stages") or []
        stage_diagnostics = item.get("stage_diagnostics") or []
        forbidden_claims_found = item.get("forbidden_claims_found") or []

        lines.extend(
            [
                f"### {item.get('case_id')} - {item.get('case_name')}",
                "",
                f"- 总分：{item.get('total_score')}",
                f"- 需要复查的 Skill：{', '.join(failed_stages) or '无'}",
                f"- JD 技能抽取命中率：{metrics.get('jd_skill_hit_rate')}",
                f"- 缺失技能识别命中率：{metrics.get('missing_skill_hit_rate')}",
                f"- 差距分析覆盖率：{metrics.get('gap_analysis_coverage')}",
                f"- 报告结构完整率：{metrics.get('report_section_hit_rate')}",
                f"- 防幻觉通过情况：{metrics.get('hallucination_pass')}",
                f"- 不建议夸大内容覆盖率：{metrics.get('do_not_overstate_coverage')}",
                f"- 改写可信度得分：{metrics.get('rewrite_trust_score')}",
                f"- 匹配分数区间通过情况：{metrics.get('score_range_pass')}",
                f"- 命中的禁用表述：{', '.join(forbidden_claims_found) or '无'}",
                "",
                "未达标项：",
                "",
            ]
        )

        if failed_items:
            for failed_item in failed_items:
                lines.append(f"- {_display_text(failed_item)}")
        else:
            lines.append("- 无")

        lines.extend(["", "阶段诊断：", ""])

        if stage_diagnostics:
            for diagnostic in stage_diagnostics:
                lines.extend(
                    [
                        f"- Skill：{diagnostic.get('stage')}",
                        f"  原因：{_display_text(diagnostic.get('reason'))}",
                        f"  指标：{diagnostic.get('metric')}",
                        f"  得分：{diagnostic.get('score')}",
                        f"  建议：{_display_text(diagnostic.get('suggestion'))}",
                    ]
                )
        else:
            lines.append("- 无")

        lines.append("")

    return "\n".join(lines)


def save_reports(
    summary: dict[str, Any],
    case_results: list[dict[str, Any]],
    raw_results: list[dict[str, Any]],
) -> tuple[Path, Path]:
    """Save JSON and Markdown evaluation reports."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    json_report_path = REPORTS_DIR / f"eval_real_{timestamp}.json"
    md_report_path = REPORTS_DIR / f"eval_real_{timestamp}.md"

    payload = {
        "summary": summary,
        "case_results": case_results,
        "raw_results": raw_results,
    }

    json_report_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    md_report_path.write_text(
        build_markdown_report(summary, case_results),
        encoding="utf-8",
    )

    return json_report_path, md_report_path


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Run real JobMatch evaluation.")
    parser.add_argument(
        "--case-id",
        default=None,
        help="Only run one case by case_id.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Only run the first N cases.",
    )
    parser.add_argument(
        "--show-error-trace",
        action="store_true",
        help="Print full traceback when a case fails.",
    )
    return parser.parse_args()


def main() -> None:
    """Run real evaluation and save reports."""
    args = parse_args()

    cases = load_cases()
    selected_cases = filter_cases(
        cases,
        case_id=args.case_id,
        limit=args.limit,
    )

    if not selected_cases:
        raise ValueError("No evaluation cases selected.")

    case_results = []
    raw_results = []

    for index, case in enumerate(selected_cases, start=1):
        case_id = case.get("case_id")
        case_name = case.get("case_name")

        print(f"[{index}/{len(selected_cases)}] Running case: {case_id} - {case_name}")

        try:
            result = run_agent_case(case)
            evaluation = evaluate_case_result(case, result)

            raw_results.append(
                {
                    "case_id": case_id,
                    "success": True,
                    "result": result,
                }
            )
            case_results.append(evaluation)

            print(f"  Score: {evaluation['total_score']}")

        except Exception as error:
            failed_result = build_failed_case_result(case, error)

            raw_results.append(
                {
                    "case_id": case_id,
                    "success": False,
                    "error": str(error),
                }
            )
            case_results.append(failed_result)

            print(f"  Failed: {error}")

            if args.show_error_trace:
                traceback.print_exc()

    summary = summarize_results(case_results)
    json_report_path, md_report_path = save_reports(
        summary,
        case_results,
        raw_results,
    )

    print("")
    print(f"Saved JSON report: {json_report_path}")
    print(f"Saved Markdown report: {md_report_path}")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
