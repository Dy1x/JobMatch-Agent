"""Resume rewrite chain.

This module rewrites resume sections according to the JD and gap analysis.
"""

import os

from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from schemas.gap_schema import GapAnalysisResult
from schemas.jd_schema import JobDescription
from schemas.match_schema import MatchResult
from schemas.resume_schema import ResumeProfile
from schemas.rewrite_schema import ResumeRewriteResult


REWRITE_SYSTEM_PROMPT = """You are a professional resume optimization assistant.

Rewrite resume sections based on the job description, resume, match result, and gap analysis.

Rules:
- Improve wording and alignment with the JD.
- Do not invent skills, project experience, companies, schools, metrics, or achievements.
- If a missing skill is not supported by the resume, put it in caution notes instead of adding it as mastered.
- Keep rewritten project descriptions concrete and truthful.
- Prefer action verbs and measurable wording only when the original resume supports it.
- If the JD or resume is written in Chinese, write the rewrite result in Chinese.
- The output must match the provided schema.

{format_instructions}
"""


REWRITE_USER_PROMPT = """Rewrite the resume based on the following inputs.

Job Description:
{jd_json}

Resume:
{resume_json}

Match Result:
{match_json}

Gap Analysis:
{gap_json}
"""


def build_deepseek_llm() -> ChatOpenAI:
    """Build the DeepSeek chat model through the OpenAI-compatible API."""
    load_dotenv()

    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError("DEEPSEEK_API_KEY is not configured. Please set it in .env.")

    return ChatOpenAI(
        model=os.getenv("MODEL_NAME", "deepseek-chat"),
        api_key=api_key,
        base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        temperature=0,
    )


def _normalize_jd(jd: JobDescription | dict) -> JobDescription:
    """Normalize JD input to a JobDescription object."""
    if isinstance(jd, JobDescription):
        return jd
    return JobDescription.model_validate(jd)


def _normalize_resume(resume: ResumeProfile | dict) -> ResumeProfile:
    """Normalize resume input to a ResumeProfile object."""
    if isinstance(resume, ResumeProfile):
        return resume
    return ResumeProfile.model_validate(resume)


def _normalize_match_result(match_result: MatchResult | dict) -> MatchResult:
    """Normalize match input to a MatchResult object."""
    if isinstance(match_result, MatchResult):
        return match_result
    return MatchResult.model_validate(match_result)


def _normalize_gap_analysis(gap_analysis: GapAnalysisResult | dict) -> GapAnalysisResult:
    """Normalize gap analysis input to a GapAnalysisResult object."""
    if isinstance(gap_analysis, GapAnalysisResult):
        return gap_analysis
    return GapAnalysisResult.model_validate(gap_analysis)


def build_rewrite_chain():
    """Build the LangChain structured resume rewrite chain."""
    parser = PydanticOutputParser(pydantic_object=ResumeRewriteResult)
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", REWRITE_SYSTEM_PROMPT),
            ("human", REWRITE_USER_PROMPT),
        ]
    ).partial(format_instructions=parser.get_format_instructions())
    llm = build_deepseek_llm()
    return prompt | llm | parser


def rewrite_resume(
    jd: JobDescription | dict,
    resume: ResumeProfile | dict,
    match_result: MatchResult | dict,
    gap_analysis: GapAnalysisResult | dict,
) -> ResumeRewriteResult:
    """Rewrite resume sections based on JD matching and gap analysis."""
    jd_obj = _normalize_jd(jd)
    resume_obj = _normalize_resume(resume)
    match_obj = _normalize_match_result(match_result)
    gap_obj = _normalize_gap_analysis(gap_analysis)

    chain = build_rewrite_chain()
    return chain.invoke(
        {
            "jd_json": jd_obj.model_dump_json(indent=2),
            "resume_json": resume_obj.model_dump_json(indent=2),
            "match_json": match_obj.model_dump_json(indent=2),
            "gap_json": gap_obj.model_dump_json(indent=2),
        }
    )


def rewrite_resume_section(section: str, jd: JobDescription | dict) -> str:
    """Keep a small compatibility helper for older callers."""
    jd_obj = _normalize_jd(jd)
    return f"Target JD: {jd_obj.title}\n\n{section.strip()}"
