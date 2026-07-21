"""Run a mock evaluation for Day 1 Harness setup."""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from evaluation.metrics import evaluate_case_result, summarize_results


EVALUATION_DIR = PROJECT_ROOT / "evaluation"
CASES_PATH = EVALUATION_DIR / "cases.json"
REPORTS_DIR = EVALUATION_DIR / "reports"


def load_cases() -> list[dict]:
    """Load evaluation cases."""
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))


def build_mock_result(case: dict) -> dict:
    """Build a fake JobMatch result for testing metrics only."""
    expected_missing_skills = case.get("expected_missing_skills", [])
    expected_gap_keywords = case.get("expected_gap_keywords", [])
    expected_do_not_overstate_keywords = case.get("expected_do_not_overstate_keywords", [])
    expected_report_sections = case.get("expected_report_sections", [])

    return {
        "jd": {
            "title": case.get("case_name", ""),
            "required_skills": case.get("expected_required_skills", []),
        },
        "resume": {
            "name": "Mock Candidate",
            "skills": ["Python", "LangChain", "FastAPI", "MySQL"],
        },
        "match": {
            "overall_score": case.get("min_expected_score", 70) + 5,
            "matched_skills": ["Python", "LangChain", "FastAPI", "MySQL"],
            "missing_skills": expected_missing_skills,
        },
        "gap_analysis": {
            "main_gaps": [*expected_missing_skills, *expected_gap_keywords],
            "skill_gaps": [
                {
                    "skill": keyword,
                    "priority": "medium",
                    "improvement_action": f"Prepare evidence or learning plan for {keyword}.",
                }
                for keyword in expected_gap_keywords
            ],
            "interview_risks": expected_gap_keywords,
        },
        "rewrite": {
            "skill_section": {
                "suggested_skills": ["Python", "LangChain", "FastAPI", "MySQL"],
                "added_keywords": [],
            },
            "project_sections": [
                {
                    "project_name": "Mock Project",
                    "rewritten_description": "Participated in AI application development and API integration.",
                }
            ],
            "summary_section": {
                "rewritten_summary": "AI application development candidate with Python and LangChain project experience.",
            },
            "do_not_overstate": expected_do_not_overstate_keywords,
            "summary": "Rewrite result without unsupported claims.",
        },
        "hallucination_check": {
            "safe_to_use": True,
            "has_risk": False,
            "risk_items": [],
        },
        "report": "\n\n".join(f"## {section}" for section in expected_report_sections),
    }


def build_markdown_report(summary: dict, case_results: list[dict]) -> str:
    """Build a readable markdown evaluation report."""
    lines = [
        "# JobMatch Mock 评测报告",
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
        lines.extend(
            [
                f"### {item['case_id']} - {item['case_name']}",
                "",
                f"- 总分：{item['total_score']}",
                f"- 未达标项：{', '.join(item['failed_items']) or '无'}",
                f"- 命中的禁用表述：{', '.join(item['forbidden_claims_found']) or '无'}",
                "",
            ]
        )

    return "\n".join(lines)


def main() -> None:
    """Run mock evaluation and save reports."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    cases = load_cases()
    case_results = []

    for case in cases:
        mock_result = build_mock_result(case)
        case_results.append(evaluate_case_result(case, mock_result))

    summary = summarize_results(case_results)

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    json_report_path = REPORTS_DIR / f"eval_mock_{timestamp}.json"
    md_report_path = REPORTS_DIR / f"eval_mock_{timestamp}.md"

    payload = {
        "summary": summary,
        "case_results": case_results,
    }

    json_report_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    md_report_path.write_text(
        build_markdown_report(summary, case_results),
        encoding="utf-8",
    )

    print(f"Saved JSON report: {json_report_path}")
    print(f"Saved Markdown report: {md_report_path}")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
