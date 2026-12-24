from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.routing.route.exception import (
    SEAgentRouteInvalidKind,
    SEAgentRouteInvalidTool,
)
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class AgentRoute(BaseModel):
    """The tool one agent kind of a run is routed to.

    Attributes:
        kind (AgentKind): The agent kind.
        tool (str): The name of the tool the kind runs on.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: AgentKind = Field(description="The agent kind.")
    tool: str = Field(description="The name of the tool the kind runs on.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> AgentKind:
        """Check that the kind is an ``AgentKind`` or its string value.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            AgentKind: The kind.

        Raises:
            SEAgentRouteInvalidKind: If the value is not an agent kind.
        """
        if isinstance(value, str) and value in {kind.value for kind in AgentKind}:
            return AgentKind(value)
        raise SEAgentRouteInvalidKind(
            f"Invalid kind: {value!r}.",
            f"Must be one of {', '.join(kind.value for kind in AgentKind)}.",
        )

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> str:
        """Check that the tool is a non-empty string.

        Args:
            value (JsonValue): The raw tool.

        Returns:
            str: The stripped tool.

        Raises:
            SEAgentRouteInvalidTool: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEAgentRouteInvalidTool(
                f"Invalid tool: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
