"""Report generation skill."""

from jobmatch_skills.report_generation_skill.schema import ReportGenerationSkillInput
from jobmatch_skills.report_generation_skill.skill import (
    report_generation_tool,
    run,
    run_with_input,
)

__all__ = ["ReportGenerationSkillInput", "report_generation_tool", "run", "run_with_input"]
