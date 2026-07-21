"""JD parsing service."""

from chains.jd_extract_chain import extract_jd
from loaders.jd_loader import load_jd_text
from schemas.jd_schema import JobDescription


def parse_jd(text: str) -> JobDescription:
    """Load, normalize, and parse a JD."""
    jd_text = load_jd_text(text)
    return extract_jd(jd_text)


def parse_jd_to_dict(text: str) -> dict:
    """Parse a JD and return a plain dictionary for API/UI responses."""
    return parse_jd(text).model_dump()
