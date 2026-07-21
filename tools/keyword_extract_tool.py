"""Keyword extraction utility."""


def extract_keywords(text: str) -> list[str]:
    """Extract simple comma-separated keywords from text."""
    return [word.strip() for word in text.split(",") if word.strip()]

