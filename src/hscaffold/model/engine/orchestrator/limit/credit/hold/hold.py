from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import ClassVar, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.limit.credit.hold.exception import (
    SECreditHoldInvalidBackoffStep,
    SECreditHoldInvalidMetBy,
    SECreditHoldInvalidReportedAt,
    SECreditHoldInvalidUntil,
)


class CreditHold(BaseModel):
    """The hold of a provider after a rate-limit answer, shared by every session.

    Attributes:
        BACKOFF_STEP_MIN (int): The least back-off step.
        until (datetime): The time before which no new agent of the provider starts, in UTC.
        reported_at (datetime): When the last rate-limit answer was reported, in UTC.
        backoff_step (int): The rate-limit answers with no delay since the back-off was last reset.
        met_by (Optional[str]): The task that met the rate limit, if known.
    """

    BACKOFF_STEP_MIN: ClassVar[int] = 0

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    until: datetime = Field(default=None, description="The time before which no new agent of the provider starts.")  # type: ignore[assignment]
    reported_at: datetime = Field(default=None, description="When the last rate-limit answer was reported.")  # type: ignore[assignment]
    backoff_step: int = Field(default=0, description="The rate-limit answers with no delay since the last reset.")
    met_by: Optional[str] = Field(default=None, description="The task that met the rate limit.")

    @field_validator("until", mode="before")
    def validate_until(cls, value: JsonValue) -> datetime:
        """Check that the time is timezone-aware, and store it in UTC.

        Args:
            value (JsonValue): The raw time, a datetime or an ISO 8601 string with an offset.

        Returns:
            datetime: The time converted to UTC.

        Raises:
            SECreditHoldInvalidUntil: If the value is not a timezone-aware time.
        """
        parsed: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.strip())
            except ValueError as error:
                raise SECreditHoldInvalidUntil(
                    f"Invalid until: {value!r}.",
                    "Must be an ISO 8601 date and time with an offset.",
                ) from error
        if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
            raise SECreditHoldInvalidUntil(
                f"Invalid until: {value!r}.",
                "Must be an ISO 8601 date and time with an offset.",
            )
        return parsed.astimezone(UTC)

    @field_validator("reported_at", mode="before")
    def validate_reported_at(cls, value: JsonValue) -> datetime:
        """Check that the time is timezone-aware, and store it in UTC.

        Args:
            value (JsonValue): The raw time, a datetime or an ISO 8601 string with an offset.

        Returns:
            datetime: The time converted to UTC.

        Raises:
            SECreditHoldInvalidReportedAt: If the value is not a timezone-aware time.
        """
        parsed: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.strip())
            except ValueError as error:
                raise SECreditHoldInvalidReportedAt(
                    f"Invalid reported_at: {value!r}.",
                    "Must be an ISO 8601 date and time with an offset.",
                ) from error
        if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
            raise SECreditHoldInvalidReportedAt(
                f"Invalid reported_at: {value!r}.",
                "Must be an ISO 8601 date and time with an offset.",
            )
        return parsed.astimezone(UTC)

    @field_validator("backoff_step", mode="before")
    def validate_backoff_step(cls, value: JsonValue) -> int:
        """Check that the back-off step is an integer of at least its minimum.

        Args:
            value (JsonValue): The raw back-off step.

        Returns:
            int: The back-off step, or ``0`` for ``None``.

        Raises:
            SECreditHoldInvalidBackoffStep: If the value is not an integer of at least the minimum.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.BACKOFF_STEP_MIN:
            raise SECreditHoldInvalidBackoffStep(
                f"Invalid backoff_step: {value!r}.",
                f"Must be an integer of at least {cls.BACKOFF_STEP_MIN}.",
            )
        return value

    @field_validator("met_by", mode="before")
    def validate_met_by(cls, value: JsonValue) -> Optional[str]:
        """Check that the task that met the rate limit is absent or a non-empty string.

        Args:
            value (JsonValue): The raw text.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SECreditHoldInvalidMetBy: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SECreditHoldInvalidMetBy(f"Invalid met_by: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    ############################
    # Publicly Exposed Methods #
    ############################

    def active(self, now: datetime) -> bool:
        """Tell whether the hold still stops new agents.

        Args:
            now (datetime): The time to judge, timezone-aware.

        Returns:
            bool: ``True`` when ``now`` is before ``until``.
        """
        return now < self.until
