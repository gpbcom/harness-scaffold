from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.timing.total.exception import (
    SEAgentTotalInvalidAgent,
    SEAgentTotalInvalidCalls,
    SEAgentTotalInvalidDurationS,
    SEAgentTotalInvalidTokens,
)


class AgentTotal(BaseModel):
    """What the calls of one agent kind add up to in a ticket run.

    Attributes:
        CALLS_MIN (ClassVar[int]): The smallest number of calls.
        DURATION_S_MIN (ClassVar[int]): The smallest duration in seconds.
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        agent (str): The kind of the agent, such as ``implementer``.
        calls (int): The number of calls.
        duration_s (int): The sum of the whole seconds of the calls.
        tokens (Optional[Dict[str, int]]): The tokens used per model name, or ``None`` when not known.
    """

    CALLS_MIN: ClassVar[int] = 1
    DURATION_S_MIN: ClassVar[int] = 0

    model_config = ConfigDict(extra="forbid", frozen=True)

    agent: str = Field(description="The kind of the agent, such as implementer.")
    calls: int = Field(description="The number of calls.")
    duration_s: int = Field(description="The sum of the whole seconds of the calls.")
    tokens: Optional[Dict[str, int]] = Field(
        default=None, description="The tokens used per model name, or None when not known."
    )

    @field_validator("agent", mode="before")
    def validate_agent(cls, value: JsonValue) -> str:
        """Check that ``agent`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped agent kind.

        Raises:
            SEAgentTotalInvalidAgent: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEAgentTotalInvalidAgent(f"Invalid agent: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("calls", mode="before")
    def validate_calls(cls, value: JsonValue) -> int:
        """Check that ``calls`` is an integer of at least ``CALLS_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number of calls.

        Raises:
            SEAgentTotalInvalidCalls: If the value is no integer, is a boolean or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.CALLS_MIN:
            raise SEAgentTotalInvalidCalls(
                f"Invalid calls: {value!r}.", f"Must be an integer of at least {cls.CALLS_MIN}."
            )
        return value

    @field_validator("duration_s", mode="before")
    def validate_duration_s(cls, value: JsonValue) -> int:
        """Check that ``duration_s`` is an integer of at least ``DURATION_S_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The seconds.

        Raises:
            SEAgentTotalInvalidDurationS: If the value is no integer, is a boolean or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.DURATION_S_MIN:
            raise SEAgentTotalInvalidDurationS(
                f"Invalid duration_s: {value!r}.",  # noqa: E501
                f"Must be an integer of at least {cls.DURATION_S_MIN}.",
            )
        return value

    @field_validator("tokens", mode="before")
    def validate_tokens(cls, value: JsonValue) -> Optional[Dict[str, int]]:
        """Check that ``tokens`` maps model names to non-negative integers.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Dict[str, int]]: The tokens with stripped names, or ``None``.

        Raises:
            SEAgentTotalInvalidTokens: If the value is no dictionary of names to non-negative integers.
        """
        if value is None:
            return None
        if not isinstance(value, dict):
            raise SEAgentTotalInvalidTokens(f"Invalid tokens: {value!r}.", "Must be a dictionary of model names.")
        tokens: Dict[str, int] = {}
        for name, count in value.items():
            text = name.strip() if isinstance(name, str) else ""
            if not text or isinstance(count, bool) or not isinstance(count, int) or count < 0:
                raise SEAgentTotalInvalidTokens(
                    f"Invalid tokens: {value!r}.",  # noqa: E501
                    "Must map non-empty model names to integers of at least 0.",
                )
            tokens[text] = count
        return tokens
