from __future__ import annotations

# Standard library imports
import re
from datetime import UTC, datetime
from typing import ClassVar, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.limit.credit.wait.enums import CreditWaitReason
from hscaffold.model.engine.orchestrator.limit.credit.wait.exception import (
    SECreditWaitInvalidProvider,
    SECreditWaitInvalidReason,
    SECreditWaitInvalidTask,
    SECreditWaitInvalidUntil,
    SECreditWaitRateLimitedWithoutUntil,
)


class CreditWait(BaseModel):
    """An agent that is ready and waits for credit, with its provider and why, as the progress report shows it.

    Attributes:
        PROVIDER_PATTERN (str): The pattern of a provider id.
        TASK_PATTERN (str): The pattern of a task id.
        task (str): The task of the waiting agent.
        provider (str): The provider the agent waits for.
        reason (CreditWaitReason): Why the agent waits.
        until (Optional[datetime]): The end of the hold when the reason is rate limited, in UTC.
        summary (str): The text of the wait in the progress report.
    """

    PROVIDER_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    TASK_PATTERN: ClassVar[str] = r"[A-Za-z0-9][A-Za-z0-9._-]*"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    task: str = Field(default=None, description="The task of the waiting agent.")  # type: ignore[assignment]
    provider: str = Field(default=None, description="The provider the agent waits for.")  # type: ignore[assignment]
    reason: CreditWaitReason = Field(default=None, description="Why the agent waits.")  # type: ignore[assignment]
    until: Optional[datetime] = Field(default=None, description="The end of the hold when rate limited.")

    @field_validator("task", mode="before")
    def validate_task(cls, value: JsonValue) -> str:
        """Check that the task id is a string of the right shape.

        Args:
            value (JsonValue): The raw task id.

        Returns:
            str: The stripped task id.

        Raises:
            SECreditWaitInvalidTask: If the value is not a string, or breaks the rule.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.TASK_PATTERN, value.strip()):
            raise SECreditWaitInvalidTask(
                f"Invalid task: {value!r}.",
                "Must start with a letter or a digit, then hold letters, digits, dots, hyphens and underscores.",
            )
        return value.strip()

    @field_validator("provider", mode="before")
    def validate_provider(cls, value: JsonValue) -> str:
        """Check that the provider id is a string of the right shape.

        Args:
            value (JsonValue): The raw provider id.

        Returns:
            str: The stripped provider id.

        Raises:
            SECreditWaitInvalidProvider: If the value is not a string, or breaks the rule.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.PROVIDER_PATTERN, value.strip()):
            raise SECreditWaitInvalidProvider(
                f"Invalid provider: {value!r}.",
                "Must be lower-case words of letters and digits joined by hyphens.",
            )
        return value.strip()

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> CreditWaitReason:
        """Check that the reason is a ``CreditWaitReason`` or its value.

        Args:
            value (JsonValue): The raw reason.

        Returns:
            CreditWaitReason: The reason.

        Raises:
            SECreditWaitInvalidReason: If the value is not a reason.
        """
        if isinstance(value, CreditWaitReason):
            return value
        if isinstance(value, str) and value in {reason.value for reason in CreditWaitReason}:
            return CreditWaitReason(value)
        raise SECreditWaitInvalidReason(
            f"Invalid reason: {value!r}.",
            f"Must be one of {', '.join(reason.value for reason in CreditWaitReason)}.",
        )

    @field_validator("until", mode="before")
    def validate_until(cls, value: JsonValue) -> Optional[datetime]:
        """Check that the time is timezone-aware, and store it in UTC.

        Args:
            value (JsonValue): The raw time, a datetime or an ISO 8601 string with an offset.

        Returns:
            Optional[datetime]: The time converted to UTC, or ``None``.

        Raises:
            SECreditWaitInvalidUntil: If the value is not a timezone-aware time.
        """
        if value is None:
            return None
        parsed: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.strip())
            except ValueError as error:
                raise SECreditWaitInvalidUntil(
                    f"Invalid until: {value!r}.",
                    "Must be an ISO 8601 date and time with an offset.",
                ) from error
        if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
            raise SECreditWaitInvalidUntil(
                f"Invalid until: {value!r}.",
                "Must be an ISO 8601 date and time with an offset.",
            )
        return parsed.astimezone(UTC)

    @model_validator(mode="after")
    def validate_rate_limit(self) -> CreditWait:  # noqa: N804
        """Check that a rate-limited wait says when the hold ends.

        Returns:
            CreditWait: The wait.

        Raises:
            SECreditWaitRateLimitedWithoutUntil: If the reason is rate limited and ``until`` is ``None``.
        """
        if self.reason is CreditWaitReason.RATE_LIMITED and self.until is None:
            raise SECreditWaitRateLimitedWithoutUntil(
                "Invalid until: None.",
                "Must be set when the reason is rate-limited.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def summary(self) -> str:
        """Build the text of the wait in the progress report.

        Returns:
            str: The text, one of three forms by reason.
        """
        match self.reason:
            case CreditWaitReason.RATE_LIMITED:
                return f"waiting for credit: {self.provider}, rate limited until {self.until:%H:%M:%S} UTC"
            case CreditWaitReason.REQUESTS_SPENT:
                return f"waiting for credit: {self.provider}, requests per minute spent"
            case CreditWaitReason.TOKENS_SPENT:
                return f"waiting for credit: {self.provider}, tokens per minute spent"
