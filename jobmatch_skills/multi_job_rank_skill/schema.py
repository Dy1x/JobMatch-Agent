"""Input schema for the multi-job ranking skill."""

from pydantic import BaseModel, Field


class MultiJobRankSkillInput(BaseModel):
    """Input data required by the multi-job ranking skill."""

    jobs: list[dict] = Field(
        min_length=1,
        description="Completed analysis result dictionaries for multiple jobs.",
    )
    use_llm_recommendation: bool = Field(
        default=True,
        description="Whether to use LLM to explain the final recommendation.",
    )
