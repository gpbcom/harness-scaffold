from __future__ import annotations

# Standard library imports
import datetime
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.bug.replay.enums import ReplayOutcome
from hscaffold.model.module.qa.bug.replay.exception import (
    SEBugReplayFailedThenMismatch,
    SEBugReplayInvalidBuild,
    SEBugReplayInvalidDate,
    SEBugReplayInvalidDegraded,
    SEBugReplayInvalidEvidence,
    SEBugReplayInvalidFailedThen,
    SEBugReplayInvalidOutcome,
)
from hscaffold.model.module.qa.model import QaModel


class BugReplay(QaModel):
    """One dated replay of a finding, whose outcome its script decided.

    Attributes:
        DATE_PATTERN (ClassVar[str]): The pattern of an ISO date, without a time.
        FAILED_THEN_MIN (ClassVar[int]): The smallest accepted ``failed_then``.
        date (datetime.date): The day of the replay.
        build (str): The name of the build it ran against, without any white space.
        outcome (ReplayOutcome): What the script said.
        degraded (bool): Whether the replay ran in degraded conditions.
        failed_then (Optional[int]): The ``failed-then`` count of a reproduced replay.
        evidence (List[str]): The relative paths, with ``/``, of the evidence.
    """

    DATE_PATTERN: ClassVar[str] = r"^\d{4}-\d{2}-\d{2}$"
    FAILED_THEN_MIN: ClassVar[int] = 0

    date: datetime.date = Field(description="The day of the replay.")
    build: str = Field(description="The name of the build it ran against, without any white space.")
    outcome: ReplayOutcome = Field(description="What the script said.")
    degraded: bool = Field(default=False, description="Whether the replay ran in degraded conditions.")
    failed_then: Optional[int] = Field(default=None, description="The ``failed-then`` count of a reproduced replay.")
    evidence: List[str] = Field(default_factory=list, description="The relative paths, with ``/``, of the evidence.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("date", mode="before")
    def validate_date(cls, value: JsonValue) -> datetime.date:
        """Check that ``date`` is an ISO date string or a date, never a datetime.

        Args:
            value (JsonValue): The raw input.

        Returns:
            datetime.date: The day.

        Raises:
            SEBugReplayInvalidDate: If the value is no date, or holds a time.
        """
        day: Optional[datetime.date] = None
        if isinstance(value, datetime.date):
            day = None if isinstance(value, datetime.datetime) else value
        else:
            text = cls._matching(value, cls.DATE_PATTERN)
            if text is not None:
                try:
                    day = datetime.date.fromisoformat(text)
                except ValueError:
                    day = None
        if day is None:
            raise SEBugReplayInvalidDate(f"Invalid date: {value!r}.", "Must be a day written YYYY-MM-DD.")
        return day

    @field_validator("build", mode="before")
    def validate_build(cls, value: JsonValue) -> str:
        """Check that ``build`` is a name without white space and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEBugReplayInvalidBuild: If the value is no such name.
        """
        text = cls._matching(value, cls.NAME_PATTERN)
        if text is None:
            raise SEBugReplayInvalidBuild(f"Invalid build: {value!r}.", "Must be a name without any white space.")
        return text

    @field_validator("outcome", mode="before")
    def validate_outcome(cls, value: JsonValue) -> ReplayOutcome:
        """Check that ``outcome`` is a member or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ReplayOutcome: The member.

        Raises:
            SEBugReplayInvalidOutcome: If the value is no member.
        """
        member = cls._member(value, ReplayOutcome)
        if member is None:
            allowed = ", ".join(item.value for item in ReplayOutcome)
            raise SEBugReplayInvalidOutcome(f"Invalid outcome: {value!r}.", f"Must be one of {allowed}.")
        return member

    @field_validator("degraded", mode="before")
    def validate_degraded(cls, value: JsonValue) -> bool:
        """Check that ``degraded`` is a bool, and read ``None`` as false.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEBugReplayInvalidDegraded: If the value is no bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEBugReplayInvalidDegraded(f"Invalid degraded: {value!r}.", "Must be true or false.")
        return value

    @field_validator("failed_then", mode="before")
    def validate_failed_then(cls, value: JsonValue) -> Optional[int]:
        """Check that ``failed_then`` is an integer of at least ``FAILED_THEN_MIN``, and read ``None`` as no value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The number, or ``None``.

        Raises:
            SEBugReplayInvalidFailedThen: If the value is no such integer.
        """
        if value is None:
            return None
        number = cls._count(value, cls.FAILED_THEN_MIN)
        if number is None:
            raise SEBugReplayInvalidFailedThen(
                f"Invalid failed-then: {value!r}.", f"Must be an integer of at least {cls.FAILED_THEN_MIN}."
            )
        return number

    @field_validator("evidence", mode="before")
    def validate_evidence(cls, value: JsonValue) -> List[str]:
        """Check that ``evidence`` is a list of relative paths, and read ``None`` as an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths.

        Raises:
            SEBugReplayInvalidEvidence: If the value is no list or one item is no relative path.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEBugReplayInvalidEvidence(f"Invalid evidence: {value!r}.", "Must be a list of relative paths.")
        paths: List[str] = []
        for item in value:
            path = cls._path(item)
            if path is None:
                raise SEBugReplayInvalidEvidence(
                    f"Invalid evidence: {item!r}.", "Must be a relative path with forward slashes."
                )
            paths.append(path)
        return paths

    @model_validator(mode="after")
    def check_failed_then(self) -> BugReplay:  # noqa: N804
        """Check that ``failed_then`` is given for a reproduced replay, and only for it.

        Returns:
            BugReplay: The replay itself.

        Raises:
            SEBugReplayFailedThenMismatch: If ``failed_then`` does not match ``outcome``.
        """
        if (self.outcome is ReplayOutcome.REPRODUCED) == (self.failed_then is None):
            raise SEBugReplayFailedThenMismatch(
                f"Invalid failed-then: {self.failed_then!r}.",
                f"Must be given only when the outcome is {ReplayOutcome.REPRODUCED.value}.",
            )
        return self
