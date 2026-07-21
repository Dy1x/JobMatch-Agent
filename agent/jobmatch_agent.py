"""Main JobMatch Agent orchestrator.

This file intentionally keeps the agent structure explicit:
- session_id: identifies one analysis session.
- system_prompt: describes the agent role.
- tools: lists all LangChain tools managed by the agent.
- workflow methods: call tools in the business order required by this project.
"""

from typing import Any
from time import perf_counter

from jobmatch_skills import JOBMATCH_SKILL_TOOLS, multi_job_rank_tool
from schemas.trace_schema import ToolTrace


JOBMATCH_AGENT_TOOLS = JOBMATCH_SKILL_TOOLS


WORKFLOW_STEPS = [
    "1. Extract structured JD information.",
    "2. Extract structured resume information.",
    "3. Score resume-JD matching.",
    "4. Analyze resume gaps.",
    "5. Rewrite resume sections.",
    "6. Check rewritten resume for unsupported claims.",
    "7. Generate markdown report.",
]


def load_system_prompt() -> str:
    """Load the system prompt for the JobMatch agent."""
    return (
        "You are JobMatch Agent, a resume-to-job matching assistant. "
        "You analyze job descriptions and resumes, then produce matching scores, "
        "gap analysis, resume rewrite suggestions, and a markdown report. "
        "Do not invent skills, project experience, companies, schools, metrics, "
        "or achievements."
    )


class JobMatchAgent:
    """Main orchestrator for the JobMatch workflow."""

    def __init__(
        self,
        session_id: str = "default-session",
        tools: list[Any] | None = None,
        use_llm_recommendation: bool | None = None,
    ) -> None:
        """Create a JobMatch agent with an explicit tool list."""
        self.session_id = session_id
        self.system_prompt = load_system_prompt()
        if tools is None:
            self.tools = JOBMATCH_AGENT_TOOLS
        elif tools and not any(tool.name == "multi_job_rank_tool" for tool in tools):
            self.tools = [*tools, multi_job_rank_tool]
        else:
            self.tools = tools
        self.tool_map = {tool.name: tool for tool in self.tools}
        self.workflow_steps = WORKFLOW_STEPS
        self.trace: list[ToolTrace] = []
        self.use_llm_recommendation = tools is None if use_llm_recommendation is None else use_llm_recommendation

    def get_tools(self) -> list[Any]:
        """Return tools managed by this agent."""
        return self.tools

    def get_tool_names(self) -> list[str]:
        """Return tool names for debugging and UI display."""
        return [tool.name for tool in self.tools]

    def _call_tool(self, tool_name: str, tool_input: dict) -> Any:
        """Call one LangChain tool by name."""
        if tool_name not in self.tool_map:
            raise ValueError(f"Tool not found: {tool_name}")

        started_at = perf_counter()
        input_keys = list(tool_input.keys())
        try:
            result = self.tool_map[tool_name].invoke(tool_input)
        except Exception as exc:
            elapsed_ms = round((perf_counter() - started_at) * 1000)
            self.trace.append(
                ToolTrace(
                    tool_name=tool_name,
                    status="error",
                    elapsed_ms=elapsed_ms,
                    input_keys=input_keys,
                    output_type="",
                    error=str(exc),
                )
            )
            raise

        elapsed_ms = round((perf_counter() - started_at) * 1000)
        self.trace.append(
            ToolTrace(
                tool_name=tool_name,
                status="success",
                elapsed_ms=elapsed_ms,
                input_keys=input_keys,
                output_type=type(result).__name__,
            )
        )
        return result

    def analyze_text_resume(self, jd_text: str, resume_text: str) -> dict:
        """Analyze a raw JD and raw resume text."""
        if not jd_text.strip():
            raise ValueError("JD text cannot be empty.")
        if not resume_text.strip():
            raise ValueError("Resume text cannot be empty.")

        jd = self._call_tool("jd_extract_tool", {"jd_text": jd_text})
        resume = self._call_tool(
            "resume_text_extract_tool",
            {"resume_text": resume_text},
        )
        return self._run_analysis_with_structured_inputs(jd, resume)

    def analyze_multiple_jds_text_resume(
        self,
        jd_texts: list[str],
        resume_text: str,
    ) -> dict:
        """Analyze one raw resume text against multiple raw JDs."""
        clean_jd_texts = [item.strip() for item in jd_texts if item.strip()]
        if len(clean_jd_texts) < 2:
            raise ValueError("At least two JD texts are required for comparison.")
        if not resume_text.strip():
            raise ValueError("Resume text cannot be empty.")

        resume = self._call_tool(
            "resume_text_extract_tool",
            {"resume_text": resume_text},
        )

        jobs = []
        for index, jd_text in enumerate(clean_jd_texts, start=1):
            trace_start = len(self.trace)
            jd = self._call_tool("jd_extract_tool", {"jd_text": jd_text})
            job_result = self._run_analysis_with_structured_inputs(jd, resume)
            job_trace = [item.model_dump() for item in self.trace[trace_start:]]
            job_result["trace"] = job_trace
            job_result["input_index"] = index
            jobs.append(job_result)

        multi_job_result = self._call_tool(
            "multi_job_rank_tool",
            {
                "jobs": jobs,
                "use_llm_recommendation": self.use_llm_recommendation,
            },
        )

        return {
            "session_id": self.session_id,
            "workflow_steps": self.workflow_steps,
            "resume": resume,
            **multi_job_result,
            "trace": [item.model_dump() for item in self.trace],
        }

    def analyze_resume_file(self, jd_text: str, resume_file_path: str) -> dict:
        """Analyze a raw JD and a local resume file."""
        if not jd_text.strip():
            raise ValueError("JD text cannot be empty.")
        if not resume_file_path.strip():
            raise ValueError("Resume file path cannot be empty.")

        jd = self._call_tool("jd_extract_tool", {"jd_text": jd_text})
        resume = self._call_tool(
            "resume_file_extract_tool",
            {"file_path": resume_file_path},
        )
        return self._run_analysis_with_structured_inputs(jd, resume)

    def _run_analysis_with_structured_inputs(self, jd: dict, resume: dict) -> dict:
        """Run match, gap analysis, rewrite, and report generation."""
        match_result = self._call_tool(
            "match_score_tool",
            {
                "jd": jd,
                "resume": resume,
            },
        )
        gap_analysis = self._call_tool(
            "gap_analysis_tool",
            {
                "jd": jd,
                "resume": resume,
                "match_result": match_result,
            },
        )
        rewrite_result = self._call_tool(
            "resume_rewrite_tool",
            {
                "jd": jd,
                "resume": resume,
                "match_result": match_result,
                "gap_analysis": gap_analysis,
            },
        )
        hallucination_check = self._call_tool(
            "hallucination_check_tool",
            {
                "resume": resume,
                "rewrite_result": rewrite_result,
            },
        )
        report_result = self._call_tool(
            "report_generation_tool",
            {
                "jd": jd,
                "resume": resume,
                "match_result": match_result,
                "gap_analysis": gap_analysis,
                "rewrite_result": rewrite_result,
                "hallucination_check": hallucination_check,
            },
        )

        return {
            "session_id": self.session_id,
            "workflow_steps": self.workflow_steps,
            "jd": jd,
            "resume": resume,
            "match": match_result,
            "gap_analysis": gap_analysis,
            "rewrite": rewrite_result,
            "hallucination_check": hallucination_check,
            "report": report_result["report"],
            "trace": [item.model_dump() for item in self.trace],
        }


def build_jobmatch_agent(session_id: str = "default-session") -> JobMatchAgent:
    """Build the default JobMatch agent."""
    return JobMatchAgent(session_id=session_id)
