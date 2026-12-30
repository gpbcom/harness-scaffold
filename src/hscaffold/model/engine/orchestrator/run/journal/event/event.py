from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import ClassVar, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.engine.orchestrator.run.journal.event.exception import (
    SEJournalEventInvalidBy,
    SEJournalEventInvalidKind,
    SEJournalEventInvalidPid,
    SEJournalEventInvalidReason,
    SEJournalEventInvalidTime,
)


class JournalEvent(BaseModel):
    """One event of a run, such as a launch, a start, a stop or an end, as the run journal records it.

    Attributes:
        PID_MIN (ClassVar[int]): The lowest process id.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        time (datetime): When the event happened, in UTC.
        kind (JournalEventKind): What happened.
        by (str): Who caused the event.
        reason (Optional[str]): Why the event happened.
        pid (Optional[int]): The id of the process the event is about.
    """

    PID_MIN: ClassVar[int] = 1

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    time: datetime = Field(description="When the event happened, in UTC.")
    kind: JournalEventKind = Field(description="What happened.")
    by: str = Field(default="engine", description="Who caused the event.")
    reason: Optional[str] = Field(default=None, description="Why the event happened.")
    pid: Optional[int] = Field(default=None, description="The id of the process the event is about.")

    @field_validator("time", mode="before")
    def validate_time(cls, value: Union[JsonValue, datetime]) -> datetime:
        """Check that ``time`` is a timezone-aware time and convert it to UTC.

        Args:
            value (Union[JsonValue, datetime]): The raw input.

        Returns:
            datetime: The time in UTC.

        Raises:
            SEJournalEventInvalidTime: If the value is no timezone-aware time.
        """
        moment: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if not isinstance(moment, datetime) or moment.tzinfo is None:
            raise SEJournalEventInvalidTime(f"Invalid time: {value!r}.", "Must be a timezone-aware ISO 8601 time.")
        return moment.astimezone(UTC)

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> JournalEventKind:
        """Check that ``kind`` is a kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JournalEventKind: The kind.

        Raises:
            SEJournalEventInvalidKind: If the value is no kind.
        """
        allowed = [kind.value for kind in JournalEventKind]
        if isinstance(value, str) and value in allowed:
            return JournalEventKind(value)
        raise SEJournalEventInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("by", mode="before")
    def validate_by(cls, value: JsonValue) -> str:
        """Check that ``by`` is a non-empty string and strip it, ``None`` becoming the engine.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEJournalEventInvalidBy: If the value is no string or is empty.
        """
        if value is None:
            return "engine"
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEJournalEventInvalidBy(f"Invalid by: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> Optional[str]:
        """Check that ``reason`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped reason, or ``None``.

        Raises:
            SEJournalEventInvalidReason: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEJournalEventInvalidReason(f"Invalid reason: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("pid", mode="before")
    def validate_pid(cls, value: JsonValue) -> Optional[int]:
        """Check that ``pid`` is an integer of at least ``PID_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The process id, or ``None``.

        Raises:
            SEJournalEventInvalidPid: If the value is no integer or is below ``PID_MIN``.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.PID_MIN:
            raise SEJournalEventInvalidPid(f"Invalid pid: {value!r}.", f"Must be an integer of at least {cls.PID_MIN}.")
        return value
