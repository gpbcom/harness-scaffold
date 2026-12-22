from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.ticket.timing.call.exception import (
    SEAgentCallEndedBeforeStarted,
    SEAgentCallInvalidAgent,
    SEAgentCallInvalidCallId,
    SEAgentCallInvalidEnded,
    SEAgentCallInvalidStarted,
    SEAgentCallInvalidTask,
    SEAgentCallInvalidTokens,
)


class AgentCall(BaseModel):
    """One agent call of a ticket run, with its times and its tokens per model.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        call_id (str): The id of the call.
        task (str): The id of the task the call worked on.
        agent (str): The kind of the agent, such as ``implementer``.
        started (datetime): When the call started, in UTC.
        ended (datetime): When the call ended, in UTC.
        tokens (Optional[Dict[str, int]]): The tokens used per model name, or ``None`` when not known.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    call_id: str = Field(description="The id of the call.")
    task: str = Field(description="The id of the task the call worked on.")
    agent: str = Field(description="The kind of the agent, such as implementer.")
    started: datetime = Field(description="When the call started, in UTC.")
    ended: datetime = Field(description="When the call ended, in UTC.")
    tokens: Optional[Dict[str, int]] = Field(
        default=None, description="The tokens used per model name, or None when not known."
    )

    @field_validator("call_id", mode="before")
    def validate_call_id(cls, value: JsonValue) -> str:
        """Check that ``call_id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEAgentCallInvalidCallId: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEAgentCallInvalidCallId(f"Invalid call-id: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("task", mode="before")
    def validate_task(cls, value: JsonValue) -> str:
        """Check that ``task`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped task id.

        Raises:
            SEAgentCallInvalidTask: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEAgentCallInvalidTask(f"Invalid task: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("agent", mode="before")
    def validate_agent(cls, value: JsonValue) -> str:
        """Check that ``agent`` is a non-empty string with no whitespace and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped agent kind.

        Raises:
            SEAgentCallInvalidAgent: If the value is no string, is empty or holds whitespace.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or len(text.split()) != 1:
            raise SEAgentCallInvalidAgent(
                f"Invalid agent: {value!r}.", "Must be a non-empty string with no whitespace."
            )
        return text

    @field_validator("started", mode="before")
    def validate_started(cls, value: Union[JsonValue, datetime]) -> datetime:
        """Check that ``started`` is a timezone-aware time and convert it to UTC.

        Args:
            value (Union[JsonValue, datetime]): The raw input.

        Returns:
            datetime: The time in UTC.

        Raises:
            SEAgentCallInvalidStarted: If the value is no timezone-aware time.
        """
        moment: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if not isinstance(moment, datetime) or moment.tzinfo is None:
            raise SEAgentCallInvalidStarted(f"Invalid started: {value!r}.", "Must be a timezone-aware ISO 8601 time.")
        return moment.astimezone(UTC)

    @field_validator("ended", mode="before")
    def validate_ended(cls, value: Union[JsonValue, datetime]) -> datetime:
        """Check that ``ended`` is a timezone-aware time and convert it to UTC.

        Args:
            value (Union[JsonValue, datetime]): The raw input.

        Returns:
            datetime: The time in UTC.

        Raises:
            SEAgentCallInvalidEnded: If the value is no timezone-aware time.
        """
        moment: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if not isinstance(moment, datetime) or moment.tzinfo is None:
            raise SEAgentCallInvalidEnded(f"Invalid ended: {value!r}.", "Must be a timezone-aware ISO 8601 time.")
        return moment.astimezone(UTC)

    @field_validator("tokens", mode="before")
    def validate_tokens(cls, value: JsonValue) -> Optional[Dict[str, int]]:
        """Check that ``tokens`` maps model names to non-negative integers.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Dict[str, int]]: The tokens with stripped names, or ``None``.

        Raises:
            SEAgentCallInvalidTokens: If the value is no dictionary of names to non-negative integers.
        """
        if value is None:
            return None
        if not isinstance(value, dict):
            raise SEAgentCallInvalidTokens(f"Invalid tokens: {value!r}.", "Must be a dictionary of model names.")
        tokens: Dict[str, int] = {}
        for name, count in value.items():
            text = name.strip() if isinstance(name, str) else ""
            if not text or isinstance(count, bool) or not isinstance(count, int) or count < 0:
                raise SEAgentCallInvalidTokens(
                    f"Invalid tokens: {value!r}.",
                    "Must map non-empty model names to integers of at least 0.",
                )
            tokens[text] = count
        return tokens

    @model_validator(mode="after")
    def validate_times(self) -> AgentCall:  # noqa: N804
        """Check that the call does not end before it starts.

        Returns:
            AgentCall: The call, unchanged.

        Raises:
            SEAgentCallEndedBeforeStarted: If ``ended`` is earlier than ``started``.
        """
        if self.ended < self.started:
            raise SEAgentCallEndedBeforeStarted(
                f"Invalid ended: {self.ended.isoformat()} is earlier than started.",
                "Must not be earlier than started.",
            )
        return self

    @property
    def duration_s(self) -> float:
        """Return the length of the call in seconds.

        Returns:
            float: The seconds between ``started`` and ``ended``.
        """
        return (self.ended - self.started).total_seconds()
