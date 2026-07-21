"""Agent tool trace schema."""

from pydantic import BaseModel, Field


class ToolTrace(BaseModel):
    """One tool execution trace record."""

    tool_name: str = Field(default="", description="Tool name.")
    status: str = Field(default="", description="Execution status: success or error.")
    elapsed_ms: int = Field(default=0, ge=0, description="Elapsed milliseconds.")
    input_keys: list[str] = Field(default_factory=list, description="Input dictionary keys.")
    output_type: str = Field(default="", description="Output Python type name.")
    error: str = Field(default="", description="Error message if the tool failed.")
