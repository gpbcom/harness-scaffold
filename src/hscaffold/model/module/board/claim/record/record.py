from __future__ import annotations

# Standard library imports
import re
from datetime import UTC, datetime
from typing import ClassVar, Dict, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.claim.enums import ClaimReleaseReason, ClaimVerification
from hscaffold.model.module.board.claim.record.exception import (
    SEClaimRecordActivityBeforeClaim,
    SEClaimRecordInvalidClaimedAt,
    SEClaimRecordInvalidHandedOverFrom,
    SEClaimRecordInvalidLastActivityAt,
    SEClaimRecordInvalidPerson,
    SEClaimRecordInvalidReleaseReason,
    SEClaimRecordInvalidTicket,
    SEClaimRecordInvalidVerified,
)


class ClaimRecord(BaseModel):
    """One claim of one ticket by one person (E-F9-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads kebab-case aliases and field names.
        TICKET_PATTERN (ClassVar[str]): The shape of a roadmap ticket id.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        ticket (str): The roadmap id of the claimed ticket.
        person (str): The id of the person who holds the claim.
        verified (ClaimVerification): How the person was verified.
        claimed_at (datetime): When the claim was made, in UTC.
        last_activity_at (datetime): When the claim last showed activity, in UTC.
        handed_over_from (Optional[str]): The person the claim was handed over from.
        release_reason (Optional[ClaimReleaseReason]): Why the claim was released.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d+$"
    REQUIRED: ClassVar[Dict[str, str]] = {
        "ticket": "ticket",
        "person": "person",
        "verified": "verified",
        "claimed_at": "claimed-at",
        "last_activity_at": "last-activity-at",
    }

    ticket: str = Field(description="The roadmap id of the claimed ticket.")
    person: str = Field(description="The id of the person who holds the claim.")
    verified: ClaimVerification = Field(description="How the person was verified.")
    claimed_at: datetime = Field(description="When the claim was made, in UTC.")
    last_activity_at: datetime = Field(description="When the claim last showed activity, in UTC.")
    handed_over_from: Optional[str] = Field(default=None, description="The person the claim was handed over from.")
    release_reason: Optional[ClaimReleaseReason] = Field(default=None, description="Why the claim was released.")

    @model_validator(mode="before")
    def validate_required(cls, data: JsonValue) -> JsonValue:
        """Give a missing required field the value ``None``, so that its own validator refuses it.

        Args:
            data (JsonValue): The raw input.

        Returns:
            JsonValue: The input, with each missing required field set to ``None``.
        """
        if not isinstance(data, dict):
            return data
        missing = {name: None for name, alias in cls.REQUIRED.items() if name not in data and alias not in data}
        return {**missing, **data}

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a roadmap ticket id.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEClaimRecordInvalidTicket: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TICKET_PATTERN, text):
            raise SEClaimRecordInvalidTicket(f"Invalid ticket: {value!r}.", "Must be a ticket id such as T6.09.")
        return text

    @field_validator("person", mode="before")
    def validate_person(cls, value: JsonValue) -> str:
        """Check that ``person`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped person id.

        Raises:
            SEClaimRecordInvalidPerson: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEClaimRecordInvalidPerson(f"Invalid person: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("verified", mode="before")
    def validate_verified(cls, value: JsonValue) -> ClaimVerification:
        """Check that ``verified`` is a ``ClaimVerification`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ClaimVerification: The verification.

        Raises:
            SEClaimRecordInvalidVerified: If the value is neither a ``ClaimVerification`` nor one of its values.
        """
        if isinstance(value, ClaimVerification):
            return value
        if isinstance(value, str) and value in {member.value for member in ClaimVerification}:
            return ClaimVerification(value)
        raise SEClaimRecordInvalidVerified(
            f"Invalid verified: {value!r}.",
            f"Must be one of: {', '.join(member.value for member in ClaimVerification)}.",
        )

    @field_validator("claimed_at", mode="before")
    def validate_claimed_at(cls, value: Union[JsonValue, datetime]) -> datetime:
        """Check that ``claimed_at`` is a timezone-aware instant and normalise it to UTC.

        Args:
            value (JsonValue): The raw input.

        Returns:
            datetime: The instant, in UTC.

        Raises:
            SEClaimRecordInvalidClaimedAt: If the value is no aware datetime or ISO 8601 string with an offset.
        """
        moment: Optional[datetime] = value if isinstance(value, datetime) else None
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if moment is None or moment.tzinfo is None or moment.utcoffset() is None:
            raise SEClaimRecordInvalidClaimedAt(
                f"Invalid claimed_at: {value!r}.", "Must be a datetime with a timezone offset."
            )
        return moment.astimezone(UTC)

    @field_validator("last_activity_at", mode="before")
    def validate_last_activity_at(cls, value: Union[JsonValue, datetime]) -> datetime:
        """Check that ``last_activity_at`` is a timezone-aware instant and normalise it to UTC.

        Args:
            value (JsonValue): The raw input.

        Returns:
            datetime: The instant, in UTC.

        Raises:
            SEClaimRecordInvalidLastActivityAt: If the value is no aware datetime or ISO 8601 string with an offset.
        """
        moment: Optional[datetime] = value if isinstance(value, datetime) else None
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if moment is None or moment.tzinfo is None or moment.utcoffset() is None:
            raise SEClaimRecordInvalidLastActivityAt(
                f"Invalid last_activity_at: {value!r}.", "Must be a datetime with a timezone offset."
            )
        return moment.astimezone(UTC)

    @field_validator("handed_over_from", mode="before")
    def validate_handed_over_from(cls, value: JsonValue) -> Optional[str]:
        """Check that ``handed_over_from`` is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped person id, or ``None``.

        Raises:
            SEClaimRecordInvalidHandedOverFrom: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEClaimRecordInvalidHandedOverFrom(
                f"Invalid handed_over_from: {value!r}.", "Must be a non-empty string."
            )
        return text

    @field_validator("release_reason", mode="before")
    def validate_release_reason(cls, value: JsonValue) -> Optional[ClaimReleaseReason]:
        """Check that ``release_reason`` is ``None``, a ``ClaimReleaseReason`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[ClaimReleaseReason]: The reason, or ``None``.

        Raises:
            SEClaimRecordInvalidReleaseReason: If the value is none of these.
        """
        if value is None or isinstance(value, ClaimReleaseReason):
            return value
        if isinstance(value, str) and value in {member.value for member in ClaimReleaseReason}:
            return ClaimReleaseReason(value)
        raise SEClaimRecordInvalidReleaseReason(
            f"Invalid release_reason: {value!r}.",
            f"Must be one of: {', '.join(member.value for member in ClaimReleaseReason)}.",
        )

    @model_validator(mode="after")
    def validate_activity(self) -> ClaimRecord:  # noqa: N804
        """Check that the last activity is not before the claim.

        Returns:
            ClaimRecord: The model.

        Raises:
            SEClaimRecordActivityBeforeClaim: If ``last_activity_at`` is before ``claimed_at``.
        """
        if self.last_activity_at < self.claimed_at:
            raise SEClaimRecordActivityBeforeClaim(
                f"Invalid last_activity_at: {self.last_activity_at!r}.", "Must not be before claimed_at."
            )
        return self
