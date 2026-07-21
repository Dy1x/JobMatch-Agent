"""Match scoring chain.

This module compares a structured JD with a structured resume by using
LangChain structured output.
"""

import os

from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from schemas.jd_schema import JobDescription
from schemas.match_schema import MatchResult
from schemas.resume_schema import ResumeProfile


MATCH_SCORE_SYSTEM_PROMPT = """You are a resume-to-job matching evaluator.

Compare the structured job description and structured resume.

Rules:
- Give an overall score from 0 to 100.
- Evaluate skills, projects, experience, education, and keyword coverage separately.
- Use concrete evidence from the resume instead of generic comments.
- Missing must-have skills should reduce the score.
- Related project experience should increase the project score.
- Do not invent resume experience or JD requirements.
- If the JD or resume is written in Chinese, write the final evaluation in Chinese.
- The output must match the provided schema.

{format_instructions}
"""


MATCH_SCORE_USER_PROMPT = """Evaluate how well the resume matches the job description.

Job Description:
{jd_json}

Resume:
{resume_json}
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


def build_match_score_chain():
    """Build the LangChain structured match scoring chain."""
    parser = PydanticOutputParser(pydantic_object=MatchResult)
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", MATCH_SCORE_SYSTEM_PROMPT),
            ("human", MATCH_SCORE_USER_PROMPT),
        ]
    ).partial(format_instructions=parser.get_format_instructions())
    llm = build_deepseek_llm()
    return prompt | llm | parser


def score_match(jd: JobDescription | dict, resume: ResumeProfile | dict) -> MatchResult:
    """Score how well a resume matches a JD."""
    jd_obj = _normalize_jd(jd)
    resume_obj = _normalize_resume(resume)

    chain = build_match_score_chain()
    return chain.invoke(
        {
            "jd_json": jd_obj.model_dump_json(indent=2),
            "resume_json": resume_obj.model_dump_json(indent=2),
        }
    )
