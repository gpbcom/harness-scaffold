from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.review.enums import FindingSeverity, ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.model.module.ticket.review.record.exception import (
    SEReviewRecordInvalidBlocking,
    SEReviewRecordInvalidFollowUps,
    SEReviewRecordInvalidMode,
    SEReviewRecordInvalidRounds,
    SEReviewRecordInvalidTicket,
    SEReviewRecordInvalidTree,
    SEReviewRecordSeverityMismatch,
)


class ReviewRecord(BaseModel):
    """The content of ``review-findings.json``: the blocking findings of a stop and the follow-ups (UC-F5-06).

    Attributes:
        TICKET_PATTERN (str): The pattern of a ticket ID.
        ROUNDS_MIN (int): The smallest number of fix rounds.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        ticket (str): The ID of the ticket reviewed.
        mode (ReviewMode): The mode of the last review.
        rounds (int): The fix rounds done.
        tree (Optional[str]): The fingerprint of the diff the last review saw.
        blocking (List[ReviewFinding]): The blocking findings left.
        follow_ups (List[ReviewFinding]): The follow-up findings.
    """

    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    ROUNDS_MIN: ClassVar[int] = 0

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    ticket: str = Field(description="The ID of the ticket reviewed.")
    mode: ReviewMode = Field(description="The mode of the last review.")
    rounds: int = Field(default=0, description="The fix rounds done.")
    tree: Optional[str] = Field(default=None, description="The fingerprint of the diff the last review saw.")
    blocking: List[ReviewFinding] = Field(default=[], description="The blocking findings left.")
    follow_ups: List[ReviewFinding] = Field(default=[], description="The follow-up findings.")

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a ticket ID and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ID.

        Raises:
            SEReviewRecordInvalidTicket: If the value is no ticket ID.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.TICKET_PATTERN, value.strip()):
            raise SEReviewRecordInvalidTicket(f"Invalid ticket: {value!r}.", f"Must match {cls.TICKET_PATTERN}.")
        return value.strip()

    @field_validator("mode", mode="before")
    def validate_mode(cls, value: JsonValue) -> ReviewMode:
        """Check that ``mode`` is a ``ReviewMode`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ReviewMode: The mode.

        Raises:
            SEReviewRecordInvalidMode: If the value is neither.
        """
        if isinstance(value, ReviewMode):
            return value
        if isinstance(value, str) and value in {member.value for member in ReviewMode}:
            return ReviewMode(value)
        raise SEReviewRecordInvalidMode(
            f"Invalid mode: {value!r}.",
            "Must be one of " + ", ".join(member.value for member in ReviewMode) + ".",
        )

    @field_validator("rounds", mode="before")
    def validate_rounds(cls, value: Optional[JsonValue]) -> int:
        """Check that ``rounds`` is an integer of at least ``ROUNDS_MIN``, never a boolean, and turn ``None`` into 0.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            int: The rounds.

        Raises:
            SEReviewRecordInvalidRounds: If the value is no integer of at least ``ROUNDS_MIN``.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.ROUNDS_MIN:
            raise SEReviewRecordInvalidRounds(
                f"Invalid rounds: {value!r}.",
                f"Must be an integer of at least {cls.ROUNDS_MIN}.",
            )
        return value

    @field_validator("tree", mode="before")
    def validate_tree(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``tree`` is a non-empty string, strip it, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped fingerprint, or ``None``.

        Raises:
            SEReviewRecordInvalidTree: If the value is no non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEReviewRecordInvalidTree(f"Invalid tree: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("blocking", mode="before")
    def validate_blocking(cls, value: Optional[JsonValue]) -> List[ReviewFinding]:
        """Check that ``blocking`` is a list of findings, validate each one, and turn ``None`` into ``[]``.

        Args:
            value (Optional[JsonValue]): The raw input, each item a ``ReviewFinding`` or a dictionary that is one.

        Returns:
            List[ReviewFinding]: The findings.

        Raises:
            SEReviewRecordInvalidBlocking: If the value is no list of findings.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEReviewRecordInvalidBlocking(f"Invalid blocking: {value!r}.", "Must be a list of findings.")
        findings: List[ReviewFinding] = []
        for position, item in enumerate(value, start=1):
            if isinstance(item, ReviewFinding):
                findings.append(item)
                continue
            if not isinstance(item, dict):
                raise SEReviewRecordInvalidBlocking(
                    f"Invalid blocking: item {position} is {item!r}.",
                    "Each finding must be a dictionary of the finding's keys.",
                )
            try:
                findings.append(ReviewFinding.model_validate(item))
            except ValidationError as error:
                raise SEReviewRecordInvalidBlocking(
                    f"Invalid blocking: item {position} is refused.",
                    "Fix that finding's fields.",
                ) from error
            except SEInvalidModelException as error:
                raise SEReviewRecordInvalidBlocking(
                    f"Invalid blocking: item {position} is refused. {error.cause}",
                    "Fix that finding's field.",
                ) from error
        return findings

    @field_validator("follow_ups", mode="before")
    def validate_follow_ups(cls, value: Optional[JsonValue]) -> List[ReviewFinding]:
        """Check that ``follow_ups`` is a list of findings, validate each one, and turn ``None`` into ``[]``.

        Args:
            value (Optional[JsonValue]): The raw input, each item a ``ReviewFinding`` or a dictionary that is one.

        Returns:
            List[ReviewFinding]: The findings.

        Raises:
            SEReviewRecordInvalidFollowUps: If the value is no list of findings.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEReviewRecordInvalidFollowUps(f"Invalid follow-ups: {value!r}.", "Must be a list of findings.")
        findings: List[ReviewFinding] = []
        for position, item in enumerate(value, start=1):
            if isinstance(item, ReviewFinding):
                findings.append(item)
                continue
            if not isinstance(item, dict):
                raise SEReviewRecordInvalidFollowUps(
                    f"Invalid follow-ups: item {position} is {item!r}.",
                    "Each finding must be a dictionary of the finding's keys.",
                )
            try:
                findings.append(ReviewFinding.model_validate(item))
            except ValidationError as error:
                raise SEReviewRecordInvalidFollowUps(
                    f"Invalid follow-ups: item {position} is refused.",
                    "Fix that finding's fields.",
                ) from error
            except SEInvalidModelException as error:
                raise SEReviewRecordInvalidFollowUps(
                    f"Invalid follow-ups: item {position} is refused. {error.cause}",
                    "Fix that finding's field.",
                ) from error
        return findings

    @model_validator(mode="after")
    def validate_severities(self) -> ReviewRecord:  # noqa: N804
        """Check that each list holds only findings of its own severity.

        Returns:
            ReviewRecord: The model, unchanged.

        Raises:
            SEReviewRecordSeverityMismatch: If a finding sits in the list of the other severity.
        """
        if any(finding.severity is not FindingSeverity.BLOCKING for finding in self.blocking):
            raise SEReviewRecordSeverityMismatch(
                "Invalid blocking: it holds a follow-up finding.",
                "Move it to follow-ups.",
            )
        if any(finding.severity is not FindingSeverity.FOLLOW_UP for finding in self.follow_ups):
            raise SEReviewRecordSeverityMismatch(
                "Invalid follow-ups: it holds a blocking finding.",
                "Move it to blocking.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def blocked(self) -> bool:
        """Tell whether a blocking finding is left.

        Returns:
            bool: True when ``blocking`` is not empty.
        """
        return bool(self.blocking)
