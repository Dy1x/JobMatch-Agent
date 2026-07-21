"""Resume parsing service."""

from chains.resume_extract_chain import extract_resume
from loaders.resume_loader import load_resume_text
from schemas.resume_schema import ResumeProfile


def parse_resume_text(text: str) -> ResumeProfile:
    """Parse resume content from raw text."""
    return extract_resume(text)


def parse_resume_file(path: str) -> ResumeProfile:
    """Load and parse a resume file."""
    resume_text = load_resume_text(path)
    return extract_resume(resume_text)


def parse_resume(path: str) -> ResumeProfile:
    """Backward-compatible alias for parsing a resume file."""
    return parse_resume_file(path)


def parse_resume_text_to_dict(text: str) -> dict:
    """Parse raw resume text and return a plain dictionary for API/UI responses."""
    return parse_resume_text(text).model_dump()


def parse_resume_file_to_dict(path: str) -> dict:
    """Parse a resume file and return a plain dictionary for API/UI responses."""
    return parse_resume_file(path).model_dump()
