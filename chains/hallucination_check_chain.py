"""LLM chain for checking hallucinations in resume rewrite results."""

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate

from chains.match_score_chain import build_deepseek_llm
from schemas.hallucination_schema import HallucinationCheckResult
from schemas.resume_schema import ResumeProfile
from schemas.rewrite_schema import ResumeRewriteResult


HALLUCINATION_CHECK_SYSTEM_PROMPT = """You are a strict resume rewrite fact-checker.

Compare the original structured resume with the rewritten resume output.

Rules:
- Mark a risk if the rewrite adds unsupported skills, companies, project experience, awards, certificates, schools, metrics, or achievements.
- Mark a risk if the rewrite upgrades participation into leading, owning, architecting, or independently building without evidence.
- Do not mark a risk when the rewrite only improves wording while preserving the same facts.
- Use concrete evidence from the original resume when available.
- If the resume or rewrite is written in Chinese, write the result in Chinese.
- The output must match the provided schema.

{format_instructions}
"""


HALLUCINATION_CHECK_USER_PROMPT = """Check whether the rewritten resume output contains unsupported claims.

Original structured resume:
{resume_json}

Rewrite output:
{rewrite_json}
"""


def build_hallucination_check_chain():
    """Build the LangChain structured hallucination check chain."""
    parser = PydanticOutputParser(pydantic_object=HallucinationCheckResult)
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", HALLUCINATION_CHECK_SYSTEM_PROMPT),
            ("human", HALLUCINATION_CHECK_USER_PROMPT),
        ]
    ).partial(format_instructions=parser.get_format_instructions())
    llm = build_deepseek_llm()
    return prompt | llm | parser


def check_rewrite_hallucination_with_llm(
    resume: ResumeProfile,
    rewrite_result: ResumeRewriteResult,
) -> HallucinationCheckResult:
    """Use an LLM to check rewritten resume content against original resume facts."""
    chain = build_hallucination_check_chain()
    return chain.invoke(
        {
            "resume_json": resume.model_dump_json(indent=2),
            "rewrite_json": rewrite_result.model_dump_json(indent=2),
        }
    )
