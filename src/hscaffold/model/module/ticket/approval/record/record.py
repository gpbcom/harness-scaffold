from __future__ import annotations

# Standard library imports
import re
from datetime import UTC, datetime
from typing import ClassVar, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_serializer, field_validator

# First-party imports
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.model.module.ticket.approval.record.exception import (
    SEApprovalRecordInvalidAccount,
    SEApprovalRecordInvalidAt,
    SEApprovalRecordInvalidKind,
    SEApprovalRecordInvalidPerson,
    SEApprovalRecordInvalidRole,
    SEApprovalRecordInvalidSubject,
    SEApprovalRecordInvalidSubjectHash,
)


class ApprovalRecord(BaseModel):
    """One approval, with who gave it and when, never rewritten (E-F9-04, BR-F9-03).

    Attributes:
        HASH_PATTERN (str): The shape of a subject hash.
        AT_FORMAT (str): The format the time is written in.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and accepts the
            field name beside the alias.
        kind (ApprovalKind): What the approval lets go ahead.
        subject (str): The ticket ID or the release version approved.
        person (str): The person who gave the approval.
        role (str): The role the person gave it as.
        at (datetime): When it was given, in UTC, to the second.
        account (str): The host login, or ``git config``.
        subject_hash (str): The hash of the subject at the time, written ``subject-hash``.
    """

    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    AT_FORMAT: ClassVar[str] = "%Y-%m-%dT%H:%M:%SZ"

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, populate_by_name=True)

    kind: ApprovalKind = Field(description="What the approval lets go ahead.")
    subject: str = Field(description="The ticket ID or the release version approved.")
    person: str = Field(description="The person who gave the approval.")
    role: str = Field(description="The role the person gave it as.")
    at: datetime = Field(description="When it was given, in UTC, to the second.")
    account: str = Field(description="The host login, or git config.")
    subject_hash: str = Field(alias="subject-hash", description="The hash of the subject at the time.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ApprovalKind:
        """Check that ``kind`` is an ``ApprovalKind`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ApprovalKind: The kind.

        Raises:
            SEApprovalRecordInvalidKind: If the value is neither.
        """
        if isinstance(value, ApprovalKind):
            return value
        if isinstance(value, str) and value in {member.value for member in ApprovalKind}:
            return ApprovalKind(value)
        raise SEApprovalRecordInvalidKind(
            f"Invalid kind: {value!r}.",
            "Must be one of " + ", ".join(member.value for member in ApprovalKind) + ".",
        )

    @field_validator("subject", mode="before")
    def validate_subject(cls, value: JsonValue) -> str:
        """Check that ``subject`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped subject.

        Raises:
            SEApprovalRecordInvalidSubject: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEApprovalRecordInvalidSubject(f"Invalid subject: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("person", mode="before")
    def validate_person(cls, value: JsonValue) -> str:
        """Check that ``person`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped person.

        Raises:
            SEApprovalRecordInvalidPerson: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEApprovalRecordInvalidPerson(f"Invalid person: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("role", mode="before")
    def validate_role(cls, value: JsonValue) -> str:
        """Check that ``role`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped role.

        Raises:
            SEApprovalRecordInvalidRole: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEApprovalRecordInvalidRole(f"Invalid role: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("at", mode="before")
    def validate_at(cls, value: JsonValue) -> datetime:
        """Check that ``at`` is an aware time, and normalise it to UTC without microseconds.

        Args:
            value (JsonValue): The raw input, a ``datetime`` or an ISO 8601 text with a zone.

        Returns:
            datetime: The time in UTC, to the second.

        Raises:
            SEApprovalRecordInvalidAt: If the value is no aware time.
        """
        moment: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError as error:
                raise SEApprovalRecordInvalidAt(
                    f"Invalid at: {value!r}.", "Must be an ISO 8601 time with a zone."
                ) from error
        if not isinstance(moment, datetime) or moment.tzinfo is None or moment.utcoffset() is None:
            raise SEApprovalRecordInvalidAt(f"Invalid at: {value!r}.", "Must be an aware time.")
        return moment.astimezone(UTC).replace(microsecond=0)

    @field_validator("account", mode="before")
    def validate_account(cls, value: JsonValue) -> str:
        """Check that ``account`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped account.

        Raises:
            SEApprovalRecordInvalidAccount: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEApprovalRecordInvalidAccount(f"Invalid account: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("subject_hash", mode="before")
    def validate_subject_hash(cls, value: JsonValue) -> str:
        """Check that ``subject_hash`` matches ``HASH_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped hash.

        Raises:
            SEApprovalRecordInvalidSubjectHash: If the value does not match.
        """
        if not isinstance(value, str) or not re.match(cls.HASH_PATTERN, value.strip()):
            raise SEApprovalRecordInvalidSubjectHash(
                f"Invalid subject-hash: {value!r}.", f"Must match {cls.HASH_PATTERN}."
            )
        return value.strip()

    @field_serializer("at")
    def serialize_at(self, value: datetime) -> str:
        """Write ``at`` as ``YYYY-MM-DDTHH:MM:SSZ``.

        Args:
            value (datetime): The time.

        Returns:
            str: The time in UTC text.
        """
        return value.astimezone(UTC).strftime(self.AT_FORMAT)
