"""Prompt templates used by LangChain chains."""

JD_EXTRACT_PROMPT = """
Extract structured job description information from the following text.
"""

RESUME_EXTRACT_PROMPT = """
Extract structured resume information from the following text.
"""

MATCH_SCORE_PROMPT = """
Compare the job description and resume, then produce a match score with evidence.
"""

GAP_ANALYSIS_PROMPT = """
Analyze missing skills, weak project descriptions, and resume improvement points.
"""

REWRITE_PROMPT = """
Rewrite the resume project description to better match the job description.
"""

