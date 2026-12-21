from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.model.module.spec.contradiction.candidate.exception import (
    SEContradictionCandidateInvalidFirst,
    SEContradictionCandidateInvalidSecond,
    SEContradictionCandidateInvalidSharedIds,
    SEContradictionCandidateInvalidStatus,
    SEContradictionCandidateSamePage,
)
from hscaffold.model.module.spec.contradiction.enums import ContradictionStatus
from hscaffold.model.module.spec.contradiction.statement.exception import SEInvalidContradictionStatementException
from hscaffold.model.module.spec.contradiction.statement.statement import ContradictionStatement


class ContradictionCandidate(BaseModel):
    """Two statements of two pages that may contradict each other.

    Attributes:
        SHARED_IDS_MIN (ClassVar[int]): The fewest ids the two statements share.
        first (ContradictionStatement): The first statement.
        second (ContradictionStatement): The second statement, on another page.
        shared_ids (List[str]): The ids both statements mention, sorted and unique.
        status (ContradictionStatus): The state of the candidate.
    """

    SHARED_IDS_MIN: ClassVar[int] = 2

    model_config = ConfigDict(extra="forbid", frozen=True)

    first: ContradictionStatement = Field(description="The first statement.")
    second: ContradictionStatement = Field(description="The second statement, on another page.")
    shared_ids: List[str] = Field(description="The ids both statements mention, sorted and unique.")
    status: ContradictionStatus = Field(default=ContradictionStatus.POSSIBLE, description="The state of the candidate.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("first", mode="before")
    def validate_first(cls, value: JsonValue) -> ContradictionStatement:
        """Check that ``first`` is a statement or a mapping of one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ContradictionStatement: The statement.

        Raises:
            SEContradictionCandidateInvalidFirst: If the value is no valid statement.
        """
        if isinstance(value, ContradictionStatement):
            return value
        if not isinstance(value, dict):
            raise SEContradictionCandidateInvalidFirst(
                f"Invalid first: {value!r}.", "Must be a contradiction statement or a mapping of one."
            )
        try:
            return ContradictionStatement.model_validate(value)
        except (SEInvalidContradictionStatementException, ValidationError) as error:
            raise SEContradictionCandidateInvalidFirst(
                f"Invalid first: {value!r}.", "Must be a valid contradiction statement."
            ) from error

    @field_validator("second", mode="before")
    def validate_second(cls, value: JsonValue) -> ContradictionStatement:
        """Check that ``second`` is a statement or a mapping of one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ContradictionStatement: The statement.

        Raises:
            SEContradictionCandidateInvalidSecond: If the value is no valid statement.
        """
        if isinstance(value, ContradictionStatement):
            return value
        if not isinstance(value, dict):
            raise SEContradictionCandidateInvalidSecond(
                f"Invalid second: {value!r}.", "Must be a contradiction statement or a mapping of one."
            )
        try:
            return ContradictionStatement.model_validate(value)
        except (SEInvalidContradictionStatementException, ValidationError) as error:
            raise SEContradictionCandidateInvalidSecond(
                f"Invalid second: {value!r}.", "Must be a valid contradiction statement."
            ) from error

    @field_validator("shared_ids", mode="before")
    def validate_shared_ids(cls, value: JsonValue) -> List[str]:
        """Check that ``shared_ids`` holds at least ``SHARED_IDS_MIN`` ids, and sort it without duplicates.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted, unique ids.

        Raises:
            SEContradictionCandidateInvalidSharedIds: If the value is no list, is too short or holds a bad id.
        """
        if not isinstance(value, (list, tuple)):
            raise SEContradictionCandidateInvalidSharedIds(
                f"Invalid shared_ids: {value!r}.", f"Must be a list of at least {cls.SHARED_IDS_MIN} distinct ids."
            )
        for item in value:
            if not isinstance(item, str) or not item or re.search(r"\s", item):
                raise SEContradictionCandidateInvalidSharedIds(
                    f"Invalid shared_ids: {item!r}.", "Must be a non-empty string with no whitespace."
                )
        ids = sorted({str(item) for item in value})
        if len(ids) < cls.SHARED_IDS_MIN:
            raise SEContradictionCandidateInvalidSharedIds(
                f"Invalid shared_ids: {value!r}.", f"Must hold at least {cls.SHARED_IDS_MIN} distinct ids."
            )
        return ids

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> ContradictionStatus:
        """Check that ``status`` is a status or its value, ``None`` becoming ``POSSIBLE``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ContradictionStatus: The status.

        Raises:
            SEContradictionCandidateInvalidStatus: If the value is no status.
        """
        if value is None:
            return ContradictionStatus.POSSIBLE
        if isinstance(value, ContradictionStatus):
            return value
        allowed = [status.value for status in ContradictionStatus]
        if isinstance(value, str) and value.strip() in allowed:
            return ContradictionStatus(value.strip())
        raise SEContradictionCandidateInvalidStatus(
            f"Invalid status: {value!r}.", f"Must be one of {', '.join(allowed)}."
        )

    @model_validator(mode="after")
    def validate_pages(self) -> ContradictionCandidate:  # noqa: N804
        """Check that the two statements are on two different pages.

        Returns:
            ContradictionCandidate: This candidate.

        Raises:
            SEContradictionCandidateSamePage: If both statements are on one page.
        """
        if self.first.page == self.second.page:
            raise SEContradictionCandidateSamePage(
                f"Invalid statements: both are on {self.first.page!r}.", "Must be on two different pages."
            )
        return self

    def with_status(self, status: ContradictionStatus) -> ContradictionCandidate:
        """Build a validated candidate with another status.

        Args:
            status (ContradictionStatus): The new status.

        Returns:
            ContradictionCandidate: The new candidate, the rest unchanged.
        """
        return ContradictionCandidate(first=self.first, second=self.second, shared_ids=self.shared_ids, status=status)
