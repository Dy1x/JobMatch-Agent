"""Gap analysis chain.

This module turns a match result into concrete resume optimization gaps.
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

GAP_ANALYSIS_SYSTEM_PROMPT = """You are a resume optimization analyst.

Analyze the gap between the job description, the resume, and the existing match result.

Rules:
- Focus on concrete resume improvement actions.
- Distinguish skill gaps, project description gaps, and keyword gaps.
- Do not invent skills, projects, schools, companies, or achievements.
- If the JD or resume is written in Chinese, write the analysis in Chinese.
- Prioritize gaps that most affect the candidate's matching score.
- The output must match the provided schema.

{format_instructions}
"""

GAP_ANALYSIS_USER_PROMPT = """Analyze the resume gaps based on the following inputs.

Job Description:
{jd_json}

Resume:
{resume_json}

Match Result:
{match_json}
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


def build_gap_analysis_chain():
    """Build the LangChain structured gap analysis chain."""
    parser = PydanticOutputParser(pydantic_object=GapAnalysisResult)
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", GAP_ANALYSIS_SYSTEM_PROMPT),
            ("human", GAP_ANALYSIS_USER_PROMPT),
        ]
    ).partial(format_instructions=parser.get_format_instructions())
    llm = build_deepseek_llm()
    return prompt | llm | parser


def analyze_gap(
        jd: JobDescription | dict,
        resume: ResumeProfile | dict,
        match_result: MatchResult | dict,
) -> GapAnalysisResult:
    """Analyze concrete gaps between a JD and a resume."""
    jd_obj = _normalize_jd(jd)
    resume_obj = _normalize_resume(resume)
    match_obj = _normalize_match_result(match_result)

    chain = build_gap_analysis_chain()
    return chain.invoke(
        {
            "jd_json": jd_obj.model_dump_json(indent=2),
            "resume_json": resume_obj.model_dump_json(indent=2),
            "match_json": match_obj.model_dump_json(indent=2),
        }
    )
