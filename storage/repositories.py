"""Database repository functions."""

import json
from datetime import datetime
from uuid import uuid4

from storage.database import get_connection


def save_analysis(record: dict, source_type: str = "text") -> dict:
    """Save an analysis record and return its summary."""
    analysis_id = uuid4().hex
    created_at = datetime.now()

    jd = record.get("jd", {})
    resume = record.get("resume", {})
    match = record.get("match", {})
    recommendation = record.get("recommendation", {})
    report = record.get("report") or record.get("comparison_report", "")

    if record.get("jobs"):
        jd_title = recommendation.get("best_job_title", "")
        overall_score = recommendation.get("best_score")
    else:
        jd_title = jd.get("title", "")
        overall_score = match.get("overall_score")

    saved = {
        "id": analysis_id,
        "created_at": created_at,
        "source_type": source_type,
        "jd_title": jd_title,
        "candidate_name": resume.get("name", ""),
        "target_position": resume.get("target_position", ""),
        "overall_score": overall_score,
        "report": report,
        "payload_json": json.dumps(record, ensure_ascii=False),
    }

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO analysis_records (
                    id,
                    created_at,
                    source_type,
                    jd_title,
                    candidate_name,
                    target_position,
                    overall_score,
                    report,
                    payload_json
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    saved["id"],
                    saved["created_at"],
                    saved["source_type"],
                    saved["jd_title"],
                    saved["candidate_name"],
                    saved["target_position"],
                    saved["overall_score"],
                    saved["report"],
                    saved["payload_json"],
                ),
            )

    return {
        "id": saved["id"],
        "created_at": saved["created_at"].isoformat(),
        "source_type": saved["source_type"],
        "jd_title": saved["jd_title"],
        "candidate_name": saved["candidate_name"],
        "target_position": saved["target_position"],
        "overall_score": saved["overall_score"],
    }


def list_analysis_records(limit: int = 20) -> list[dict]:
    """List recent analysis record summaries."""
    safe_limit = max(1, min(limit, 100))
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    id,
                    created_at,
                    source_type,
                    jd_title,
                    candidate_name,
                    target_position,
                    overall_score
                FROM analysis_records
                ORDER BY created_at DESC
                LIMIT %s
                """,
                (safe_limit,),
            )
            rows = cursor.fetchall()

    return [_serialize_record_summary(row) for row in rows]


def get_analysis_record(analysis_id: str) -> dict | None:
    """Return one complete analysis record."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    id,
                    created_at,
                    source_type,
                    jd_title,
                    candidate_name,
                    target_position,
                    overall_score,
                    report,
                    payload_json
                FROM analysis_records
                WHERE id = %s
                """,
                (analysis_id,),
            )
            row = cursor.fetchone()

    if row is None:
        return None

    result = _serialize_record_summary(row)
    result["report"] = row["report"]
    result["payload"] = json.loads(row["payload_json"])
    return result


def _serialize_record_summary(row: dict) -> dict:
    """Serialize a MySQL row for JSON responses."""
    created_at = row.get("created_at")
    if hasattr(created_at, "isoformat"):
        created_at = created_at.isoformat()

    return {
        "id": row.get("id"),
        "created_at": created_at,
        "source_type": row.get("source_type"),
        "jd_title": row.get("jd_title"),
        "candidate_name": row.get("candidate_name"),
        "target_position": row.get("target_position"),
        "overall_score": row.get("overall_score"),
    }
