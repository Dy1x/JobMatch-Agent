"""Load resume content from different formats."""

from pathlib import Path

from pypdf import PdfReader


def _load_pdf_text(path: Path) -> str:
    """Load text from a PDF resume."""
    reader = PdfReader(str(path))
    page_texts = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(page_texts).strip()


def load_resume_text(path: str) -> str:
    """Load resume text from a PDF, plain text, or markdown file."""
    resume_path = Path(path)
    if not resume_path.exists():
        raise FileNotFoundError(f"Resume file not found: {resume_path}")

    suffix = resume_path.suffix.lower()
    if suffix == ".pdf":
        return _load_pdf_text(resume_path)
    if suffix in {".txt", ".md"}:
        return resume_path.read_text(encoding="utf-8").strip()

    raise ValueError(f"Unsupported resume file type: {suffix}")
