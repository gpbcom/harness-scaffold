from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict, List, Optional, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    field_serializer,
    field_validator,
    model_validator,
)

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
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
        tokens (Optional[List[CountEntry]]): The tokens used per model name, or ``None`` when not known.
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
    tokens: Optional[List[CountEntry]] = Field(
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
    def validate_tokens(cls, value: Union[JsonValue, List[CountEntry]]) -> Optional[List[CountEntry]]:
        """Read ``tokens`` from a mapping of model name to count or from a list, ``None`` staying ``None``.

        Args:
            value (Union[JsonValue, List[CountEntry]]): The raw input.

        Returns:
            Optional[List[CountEntry]]: The tokens with stripped names, or ``None``.

        Raises:
            SEAgentCallInvalidTokens: If the value is no mapping or list, a name is empty or given twice, or a count
                is no integer of at least 0.
        """
        if value is None:
            return None
        refusal = SEAgentCallInvalidTokens(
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
