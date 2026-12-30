from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.refusal.exception import (
    SEHookRefusalInvalidHook,
    SEHookRefusalInvalidTool,
)


class HookRefusal(BaseModel):
    """One refusal of a hook during an agent run.

    Attributes:
        hook (str): The name of the hook that refused.
        tool (AgentTool): The agent tool whose call was refused.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hook: str = Field(description="The name of the hook that refused.")
    tool: AgentTool = Field(description="The agent tool whose call was refused.")

    @field_validator("hook", mode="before")
    def validate_hook(cls, value: Optional[JsonValue]) -> str:
        """Check that the hook is a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw hook name.

        Returns:
            str: The stripped hook name.

        Raises:
            SEHookRefusalInvalidHook: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEHookRefusalInvalidHook(
                f"Invalid hook: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: Optional[JsonValue]) -> AgentTool:
        """Check that the tool is an agent tool or its value.

        Args:
            value (Optional[JsonValue]): The raw tool.

        Returns:
            AgentTool: The agent tool.

        Raises:
            SEHookRefusalInvalidTool: If the value names no agent tool.
        """
        if not isinstance(value, str) or value.strip() not in [tool.value for tool in AgentTool]:
            raise SEHookRefusalInvalidTool(
                f"Invalid tool: {value!r}.",
                f"Must be one of {', '.join(tool.value for tool in AgentTool)}.",
            )
        return AgentTool(value.strip())
