from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.limit.throttle.wait.enums import ThrottleWaitReason
from hscaffold.model.engine.orchestrator.limit.throttle.wait.exception import (
    SEThrottleWaitInvalidReason,
    SEThrottleWaitInvalidSince,
    SEThrottleWaitInvalidTask,
    SEThrottleWaitInvalidUntil,
)


class ThrottleWait(BaseModel):
    """An agent waiting for the machine throttle to let it start.

    Attributes:
        task (str): The task of the agent.
        reason (ThrottleWaitReason): Why the agent waits.
        since (datetime): When the task first waited, in UTC.
        until (Optional[datetime]): The end of the hold, in UTC, for a rate limit.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    task: str = Field(default=None, description="The task of the agent.")  # type: ignore[assignment]
    reason: ThrottleWaitReason = Field(default=None, description="Why the agent waits.")  # type: ignore[assignment]
    since: datetime = Field(default=None, description="When the task first waited, in UTC.")  # type: ignore[assignment]
    until: Optional[datetime] = Field(default=None, description="The end of the hold, in UTC, for a rate limit.")

    @field_validator("task", mode="before")
    def validate_task(cls, value: JsonValue) -> str:
        """Check that the task is a non-empty string.

        Args:
            value (JsonValue): The raw text.

        Returns:
            str: The stripped text.

        Raises:
            SEThrottleWaitInvalidTask: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEThrottleWaitInvalidTask(f"Invalid task: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> ThrottleWaitReason:
        """Check that the reason is one of the wait reasons.

        Args:
            value (JsonValue): The raw reason.

        Returns:
            ThrottleWaitReason: The reason.

        Raises:
            SEThrottleWaitInvalidReason: If the value is not a wait reason.
        """
        if not isinstance(value, str) or value not in list(ThrottleWaitReason):
            raise SEThrottleWaitInvalidReason(
                f"Invalid reason: {value!r}.", f"Must be one of {', '.join(ThrottleWaitReason)}."
            )
        return ThrottleWaitReason(value)

    @field_validator("since", mode="before")
    def validate_since(cls, value: JsonValue) -> datetime:
        """Check that the time is timezone-aware, and store it in UTC.

        Args:
            value (JsonValue): The raw time, a datetime or an ISO 8601 string with an offset.

        Returns:
            datetime: The time converted to UTC.

        Raises:
            SEThrottleWaitInvalidSince: If the value is not a timezone-aware time.
        """
        parsed: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.strip())
            except ValueError as error:
                raise SEThrottleWaitInvalidSince(
                    f"Invalid since: {value!r}.", "Must be an ISO 8601 date and time with an offset."
                ) from error
        if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
            raise SEThrottleWaitInvalidSince(
                f"Invalid since: {value!r}.", "Must be an ISO 8601 date and time with an offset."
            )
        return parsed.astimezone(UTC)

    @field_validator("until", mode="before")
    def validate_until(cls, value: JsonValue) -> Optional[datetime]:
        """Check that the time is absent or timezone-aware, and store it in UTC.

        Args:
            value (JsonValue): The raw time, a datetime or an ISO 8601 string with an offset.

        Returns:
            Optional[datetime]: The time converted to UTC, or ``None``.

        Raises:
            SEThrottleWaitInvalidUntil: If the value is not a timezone-aware time.
        """
        if value is None:
            return None
        parsed: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.strip())
            except ValueError as error:
                raise SEThrottleWaitInvalidUntil(
                    f"Invalid until: {value!r}.", "Must be an ISO 8601 date and time with an offset."
                ) from error
        if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
            raise SEThrottleWaitInvalidUntil(
                f"Invalid until: {value!r}.", "Must be an ISO 8601 date and time with an offset."
            )
        return parsed.astimezone(UTC)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def summary(self) -> str:
        """Say which task waits, since when and why.

        Returns:
            str: One sentence, its times in UTC as ``HH:MM:SS``.
        """
        match self.reason:
            case ThrottleWaitReason.RUNNING_FULL:
                why = "the agents running are at their cap"
            case ThrottleWaitReason.STARTS_SPENT:
                why = "the starts of the window are spent"
            case ThrottleWaitReason.RATE_LIMITED:
                why = "rate limited" if self.until is None else f"rate limited until {self.until:%H:%M:%S}"
        return f"{self.task} waits since {self.since:%H:%M:%S}: {why}."
