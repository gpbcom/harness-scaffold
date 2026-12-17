from __future__ import annotations

# Standard library imports
import re
from datetime import UTC, datetime
from typing import ClassVar, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.limit.credit.grant.exception import (
    SECreditGrantInvalidProvider,
    SECreditGrantInvalidShare,
    SECreditGrantInvalidShareId,
    SECreditGrantInvalidTakenAt,
    SECreditGrantInvalidTask,
)
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare


class CreditGrant(BaseModel):
    """The credit an agent was given to start, written as JSON in the ledger every session shares.

    Attributes:
        PROVIDER_PATTERN (str): The pattern of a provider id.
        TASK_PATTERN (str): The pattern of a task id.
        SHARE_ID_PATTERN (str): The pattern of a share id.
        provider (str): The provider whose budget the share comes from.
        task (str): The task of the agent.
        share (CreditShare): The share the agent was given.
        taken_at (datetime): When the share was taken, in UTC.
        share_id (Optional[str]): The id of the share in the ledger, or ``None`` without a budget.
    """

    PROVIDER_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    TASK_PATTERN: ClassVar[str] = r"[A-Za-z0-9][A-Za-z0-9._-]*"
    SHARE_ID_PATTERN: ClassVar[str] = r"[0-9a-f]{32}"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    provider: str = Field(default=None, description="The provider whose budget the share comes from.")  # type: ignore[assignment]
    task: str = Field(default=None, description="The task of the agent.")  # type: ignore[assignment]
    share: CreditShare = Field(default=None, description="The share the agent was given.")  # type: ignore[assignment]
    taken_at: datetime = Field(default=None, description="When the share was taken, in UTC.")  # type: ignore[assignment]
    share_id: Optional[str] = Field(default=None, description="The id of the share in the ledger, if any.")

    @field_validator("provider", mode="before")
    def validate_provider(cls, value: JsonValue) -> str:
        """Check that the provider id is a string of the right shape.

        Args:
            value (JsonValue): The raw provider id.

        Returns:
            str: The stripped provider id.

        Raises:
            SECreditGrantInvalidProvider: If the value is not a string, or breaks the rule.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.PROVIDER_PATTERN, value.strip()):
            raise SECreditGrantInvalidProvider(
                f"Invalid provider: {value!r}.",
                "Must be lower-case words of letters and digits joined by hyphens.",
            )
        return value.strip()

    @field_validator("task", mode="before")
    def validate_task(cls, value: JsonValue) -> str:
        """Check that the task id is a string of the right shape.

        Args:
            value (JsonValue): The raw task id.

        Returns:
            str: The stripped task id.

        Raises:
            SECreditGrantInvalidTask: If the value is not a string, or breaks the rule.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.TASK_PATTERN, value.strip()):
            raise SECreditGrantInvalidTask(
                f"Invalid task: {value!r}.",
                "Must start with a letter or a digit, then hold letters, digits, dots, hyphens and underscores.",
            )
        return value.strip()

    @field_validator("share", mode="before")
    def validate_share(cls, value: JsonValue) -> CreditShare:
        """Check that the share is a ``CreditShare`` or a mapping of one.

        Args:
            value (JsonValue): The raw share.

        Returns:
            CreditShare: The share.

        Raises:
            SECreditGrantInvalidShare: If the value is neither a share nor a mapping.
        """
        if isinstance(value, CreditShare):
            return value
        if isinstance(value, dict):
            return CreditShare.model_validate(value)
        raise SECreditGrantInvalidShare(
            f"Invalid share: {value!r}.",
            "Must be a credit share or a mapping of one.",
        )

    @field_validator("taken_at", mode="before")
    def validate_taken_at(cls, value: JsonValue) -> datetime:
        """Check that the time is timezone-aware, and store it in UTC.

        Args:
            value (JsonValue): The raw time, a datetime or an ISO 8601 string with an offset.

        Returns:
            datetime: The time converted to UTC.

        Raises:
            SECreditGrantInvalidTakenAt: If the value is not a timezone-aware time.
        """
        parsed: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.strip())
            except ValueError as error:
                raise SECreditGrantInvalidTakenAt(
                    f"Invalid taken_at: {value!r}.",
                    "Must be an ISO 8601 date and time with an offset.",
                ) from error
        if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
            raise SECreditGrantInvalidTakenAt(
                f"Invalid taken_at: {value!r}.",
                "Must be an ISO 8601 date and time with an offset.",
            )
        return parsed.astimezone(UTC)

    @field_validator("share_id", mode="before")
    def validate_share_id(cls, value: JsonValue) -> Optional[str]:
        """Check that the share id is absent or 32 lower-case hexadecimal characters.

        Args:
            value (JsonValue): The raw share id.

        Returns:
            Optional[str]: The stripped share id, or ``None``.

        Raises:
            SECreditGrantInvalidShareId: If the value is neither ``None`` nor a share id.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not re.fullmatch(cls.SHARE_ID_PATTERN, value.strip()):
            raise SECreditGrantInvalidShareId(
                f"Invalid share_id: {value!r}.",
                "Must be 32 lower-case hexadecimal characters.",
            )
        return value.strip()
