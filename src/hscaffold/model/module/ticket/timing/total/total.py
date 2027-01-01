from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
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
        tokens (Optional[List[CountEntry]]): The tokens used per model name, or ``None`` when not known.
    """

    CALLS_MIN: ClassVar[int] = 1
    DURATION_S_MIN: ClassVar[int] = 0

    model_config = ConfigDict(extra="forbid", frozen=True)

    agent: str = Field(description="The kind of the agent, such as implementer.")
    calls: int = Field(description="The number of calls.")
    duration_s: int = Field(description="The sum of the whole seconds of the calls.")
    tokens: Optional[List[CountEntry]] = Field(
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
    def validate_tokens(cls, value: Union[JsonValue, List[CountEntry]]) -> Optional[List[CountEntry]]:
        """Read ``tokens`` from a mapping of model name to count or from a list, ``None`` staying ``None``.

        Args:
            value (Union[JsonValue, List[CountEntry]]): The raw input.

        Returns:
            Optional[List[CountEntry]]: The tokens with stripped names, or ``None``.

        Raises:
            SEAgentTotalInvalidTokens: If the value is no mapping or list, a name is empty or given twice, or a count
                is no integer of at least 0.
        """
        if value is None:
            return None
        refusal = SEAgentTotalInvalidTokens(
            f"Invalid tokens: {value!r}.",  # noqa: E501
            "Must map non-empty model names to integers of at least 0.",
        )
        items: List[Union[JsonValue, CountEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": name, "count": count} for name, count in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        tokens: Dict[str, CountEntry] = {}
        for item in items:
            try:
                entry = CountEntry.model_validate(item)
                stripped = CountEntry(key=entry.key.strip(), count=entry.count)
            except (SEInvalidModelException, ValidationError) as error:
                raise refusal from error
            if stripped.key in tokens:
                raise refusal
            tokens[stripped.key] = stripped
        return list(tokens.values())

    @field_serializer("tokens")
    def serialize_tokens(self, tokens: Optional[List[CountEntry]]) -> Optional[Dict[str, int]]:
        """Write ``tokens`` back as the mapping of model name to count.

        Args:
            tokens (Optional[List[CountEntry]]): The counts of each model.

        Returns:
            Optional[Dict[str, int]]: The count of each model name, or ``None``.
        """
        return None if tokens is None else {entry.key: entry.count for entry in tokens}
