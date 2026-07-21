"""FastAPI application entry point for JobMatch Agent."""

import shutil
from uuid import uuid4
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from agent import build_jobmatch_agent
from storage.database import init_database
from storage.repositories import (
    get_analysis_record,
    list_analysis_records,
    save_analysis,
)


PROJECT_ROOT = Path(__file__).resolve().parent
FRONTEND_INDEX = PROJECT_ROOT / "frontend" / "index.html"
UPLOAD_DIR = PROJECT_ROOT / "uploads"

app = FastAPI(title="JobMatch Agent API", version="0.1.0")
init_database()


class AnalyzeRequest(BaseModel):
    """Request body for one complete resume matching analysis."""

    jd_text: str = Field(min_length=1, description="Raw job description text.")
    resume_text: str = Field(min_length=1, description="Raw resume text.")


class AnalyzeMultipleRequest(BaseModel):
    """Request body for one resume against multiple JDs."""

    jd_texts: list[str] = Field(min_length=2, description="Raw JD text list.")
    resume_text: str = Field(min_length=1, description="Raw resume text.")


@app.get("/")
def index() -> FileResponse:
    """Serve the web page."""
    return FileResponse(FRONTEND_INDEX)


@app.get("/api/health")
def health_check() -> dict:
    """Return service health status."""
    return {"status": "ok"}


@app.post("/api/analyze")
def analyze_resume(request: AnalyzeRequest) -> dict:
    """Run the full JobMatch workflow."""
    try:
        agent = build_jobmatch_agent()
        result = agent.analyze_text_resume(request.jd_text, request.resume_text)
        saved_record = save_analysis(result, source_type="text")
        result["analysis_id"] = saved_record["id"]
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/api/analyze-multiple")
def analyze_multiple_jobs(request: AnalyzeMultipleRequest) -> dict:
    """Run one resume against multiple job descriptions."""
    try:
        agent = build_jobmatch_agent()
        result = agent.analyze_multiple_jds_text_resume(
            request.jd_texts,
            request.resume_text,
        )
        saved_record = save_analysis(result, source_type="multi_text")
        result["analysis_id"] = saved_record["id"]
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/api/analyze-file")
def analyze_resume_file(
    jd_text: str = Form(..., min_length=1),
    resume_file: UploadFile = File(...),
) -> dict:
    """Run the full JobMatch workflow with an uploaded resume file."""
    suffix = Path(resume_file.filename or "").suffix.lower()
    if suffix not in {".pdf", ".txt", ".md"}:
        raise HTTPException(
            status_code=400,
            detail="Only .pdf, .txt, and .md resume files are supported.",
        )

    UPLOAD_DIR.mkdir(exist_ok=True)
    safe_name = f"{uuid4().hex}{suffix}"
    saved_path = UPLOAD_DIR / safe_name

    try:
        with saved_path.open("wb") as file:
            shutil.copyfileobj(resume_file.file, file)

        agent = build_jobmatch_agent()
        result = agent.analyze_resume_file(jd_text, str(saved_path))
        saved_record = save_analysis(result, source_type=suffix.lstrip("."))
        result["analysis_id"] = saved_record["id"]
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    finally:
        resume_file.file.close()
        if saved_path.exists():
            saved_path.unlink()


@app.get("/api/history")
def list_history(limit: int = 20) -> dict:
    """List recent analysis records."""
    return {"items": list_analysis_records(limit=limit)}


@app.get("/api/history/{analysis_id}")
def get_history_detail(analysis_id: str) -> dict:
    """Return one analysis record with its full payload and report."""
    record = get_analysis_record(analysis_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Analysis record not found.")
    return record


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8000)
