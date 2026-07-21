"""Multi-job ranking skill entry point."""

from typing import Any

from langchain_core.tools import tool

from jobmatch_skills.multi_job_rank_skill.schema import MultiJobRankSkillInput
from services.multi_job_service import build_multi_job_result


def run(
    jobs: list[dict[str, Any]],
    use_llm_recommendation: bool = True,
) -> dict[str, Any]:
    """Rank analyzed job results and build recommendation output."""
    skill_input = MultiJobRankSkillInput(
        jobs=jobs,
        use_llm_recommendation=use_llm_recommendation,
    )
    return build_multi_job_result(
        skill_input.jobs,
        use_llm_recommendation=skill_input.use_llm_recommendation,
    )


def run_with_input(skill_input: MultiJobRankSkillInput | dict[str, Any]) -> dict[str, Any]:
    """Run the skill with a Pydantic input object or a plain dictionary."""
    if isinstance(skill_input, dict):
        skill_input = MultiJobRankSkillInput.model_validate(skill_input)
    return run(skill_input.jobs, skill_input.use_llm_recommendation)


@tool("multi_job_rank_tool", args_schema=MultiJobRankSkillInput)
def multi_job_rank_tool(
    jobs: list[dict],
    use_llm_recommendation: bool = True,
) -> dict[str, Any]:
    """Rank analyzed job results and build recommendation output."""
    return run(jobs, use_llm_recommendation=use_llm_recommendation)
