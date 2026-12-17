from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from hscaffold.model.engine.orchestrator.run.progress.agent.line.exception import (
    SEProgressAgentLineInvalidAgent,
    SEProgressAgentLineInvalidDoing,
    SEProgressAgentLineInvalidResult,
    SEProgressAgentLineInvalidState,
    SEProgressAgentLineInvalidTaskId,
    SEProgressAgentLineInvalidTier,
    SEProgressAgentLineInvalidTokens,
)


class ProgressAgentLine(BaseModel):
    """One agent's line of the progress report.

    Attributes:
        task_id (str): The identifier of the task the agent works on.
        agent (str): The agent kind, such as ``test-writer``.
        tier (str): The capability tier, ``-`` when not known.
        state (AgentLineState): Whether the agent is running or waiting.
        doing (str): What the agent is doing now.
        result (str): The result of the agent so far, ``-`` when none.
        tokens (Optional[int]): The tokens spent so far, ``None`` when not known.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    task_id: str = Field(description="The identifier of the task the agent works on.")
    agent: str = Field(description="The agent kind, such as test-writer.")
    tier: str = Field(default="-", description="The capability tier, - when not known.")
    state: AgentLineState = Field(description="Whether the agent is running or waiting.")
    doing: str = Field(description="What the agent is doing now.")
    result: str = Field(default="-", description="The result of the agent so far, - when none.")
    tokens: Optional[int] = Field(default=None, description="The tokens spent so far, None when not known.")

    @field_validator("task_id", mode="before")
    def validate_task_id(cls, value: Optional[JsonValue]) -> str:
        """Check that the task id is a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw task id.

        Returns:
            str: The stripped task id.

        Raises:
            SEProgressAgentLineInvalidTaskId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEProgressAgentLineInvalidTaskId(
                f"Invalid task_id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("agent", mode="before")
    def validate_agent(cls, value: Optional[JsonValue]) -> str:
        """Check that the agent is a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw agent.

        Returns:
            str: The stripped agent.

        Raises:
            SEProgressAgentLineInvalidAgent: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEProgressAgentLineInvalidAgent(
                f"Invalid agent: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("tier", mode="before")
    def validate_tier(cls, value: Optional[JsonValue]) -> str:
        """Check that the tier is a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw tier.

        Returns:
            str: The stripped tier.

        Raises:
            SEProgressAgentLineInvalidTier: If the value is not a non-empty string.
        """
        if value is None:
            return "-"
        if not isinstance(value, str) or not value.strip():
            raise SEProgressAgentLineInvalidTier(
                f"Invalid tier: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> AgentLineState:
        """Check that the state is an ``AgentLineState`` or its string value.

        Args:
            value (JsonValue): The raw state.

        Returns:
            AgentLineState: The state.

        Raises:
            SEProgressAgentLineInvalidState: If the value is not a state.
        """
        if isinstance(value, AgentLineState):
            return value
        if isinstance(value, str) and value in {state.value for state in AgentLineState}:
            return AgentLineState(value)
        raise SEProgressAgentLineInvalidState(
            f"Invalid state: {value!r}.",
            f"Must be one of {', '.join(state.value for state in AgentLineState)}.",
        )

    @field_validator("doing", mode="before")
    def validate_doing(cls, value: Optional[JsonValue]) -> str:
        """Check that the doing is a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw doing.

        Returns:
            str: The stripped doing.

        Raises:
            SEProgressAgentLineInvalidDoing: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEProgressAgentLineInvalidDoing(
                f"Invalid doing: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("result", mode="before")
    def validate_result(cls, value: Optional[JsonValue]) -> str:
        """Check that the result is a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw result.

        Returns:
            str: The stripped result.

        Raises:
            SEProgressAgentLineInvalidResult: If the value is not a non-empty string.
        """
        if value is None:
            return "-"
        if not isinstance(value, str) or not value.strip():
            raise SEProgressAgentLineInvalidResult(
                f"Invalid result: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("tokens", mode="before")
    def validate_tokens(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that the tokens are ``None`` or an integer of at least zero.

        Args:
            value (Optional[JsonValue]): The raw tokens.

        Returns:
            Optional[int]: The tokens, ``None`` when not known.

        Raises:
            SEProgressAgentLineInvalidTokens: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SEProgressAgentLineInvalidTokens(
                f"Invalid tokens: {value!r}.",
                "Must be None or an integer of at least 0.",
            )
        return value
