"""LLM recommendation chain for multi-job ranking.

The ranking score is calculated by business rules first. This chain explains
the ranked result and gives a concrete application strategy.
"""

import json
from typing import Any

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate

from chains.match_score_chain import build_deepseek_llm
from schemas.comparison_schema import JobRecommendation


JOB_RECOMMENDATION_SYSTEM_PROMPT = """You are a career application strategy assistant.

You receive ranked job matching results. The ranking order and ranking_score
have already been calculated by deterministic business rules.

Rules:
- Respect the provided ranking order. Do not choose a lower-ranked job unless the data clearly says the top job is risky.
- Explain the recommendation with concrete evidence from the comparison data.
- Give a practical application strategy for the candidate.
- Mention one main preparation risk.
- Do not invent resume experience, companies, schools, or skills.
- If the input is in Chinese, write the recommendation in Chinese.
- The output must match the provided schema.

{format_instructions}
"""


JOB_RECOMMENDATION_USER_PROMPT = """Explain the best job recommendation.

Ranked comparison:
{comparison_json}

Top job detail:
{top_job_json}
"""


def build_job_recommendation_chain():
    """Build the LangChain structured recommendation chain."""
    parser = PydanticOutputParser(pydantic_object=JobRecommendation)
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", JOB_RECOMMENDATION_SYSTEM_PROMPT),
            ("human", JOB_RECOMMENDATION_USER_PROMPT),
        ]
    ).partial(format_instructions=parser.get_format_instructions())
    llm = build_deepseek_llm()
    return prompt | llm | parser


def recommend_best_job(
    comparison: list[dict[str, Any]],
    top_job: dict[str, Any],
) -> JobRecommendation:
    """Generate an LLM recommendation for the ranked job list."""
    chain = build_job_recommendation_chain()
    return chain.invoke(
        {
            "comparison_json": json.dumps(comparison, ensure_ascii=False, indent=2),
            "top_job_json": json.dumps(top_job, ensure_ascii=False, indent=2),
        }
    )
