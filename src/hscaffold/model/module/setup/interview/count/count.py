from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.count.exception import (
    SEPartCountInvalidCount,
    SEPartCountInvalidPart,
    SEPartCountUnbalanced,
)
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart


class PartCount(InterviewModel):
    """One row of the interview's coverage table, its topics counted by state.

    Attributes:
        TOTAL (ClassVar[str]): The part of the row that sums the others.
        part (str): A part of the interview, or ``TOTAL``.
        topics (int): The number of topics of the part.
        answered (int): The number of answered topics.
        proposed (int): The number of proposed topics.
        open (int): The number of open topics.
        not_applicable (int): The number of topics that do not apply.
        to_do (int): The number of topics still to do.
    """

    TOTAL: ClassVar[str] = "total"

    part: str = Field(description="A part of the interview, or total.")
    topics: int = Field(description="The number of topics of the part.")
    answered: int = Field(description="The number of answered topics.")
    proposed: int = Field(description="The number of proposed topics.")
    open: int = Field(description="The number of open topics.")
    not_applicable: int = Field(description="The number of topics that do not apply.")
    to_do: int = Field(description="The number of topics still to do.")

    @field_validator("part", mode="before")
    def validate_part(cls, value: JsonValue) -> str:
        """Check that ``part`` is a part of the interview or the total.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The part.

        Raises:
            SEPartCountInvalidPart: If the value is neither.
        """
        parts = [*[part.value for part in InterviewPart], cls.TOTAL]
        if isinstance(value, str) and value in parts:
            return str(value)
        raise SEPartCountInvalidPart(f"Invalid part: {value!r}.", f"Must be one of {', '.join(parts)}.")

    @field_validator("topics", "answered", "proposed", "open", "not_applicable", "to_do", mode="before")
    def validate_counts(cls, value: JsonValue) -> int:
        """Check that a count is an integer of 0 or more.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The count.

        Raises:
            SEPartCountInvalidCount: If the value is no integer, is a bool or is below 0.
        """
        if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
            return value
        raise SEPartCountInvalidCount(f"Invalid count: {value!r}.", "Must be a whole number of 0 or more.")

    @model_validator(mode="after")
    def validate_part_count(self) -> PartCount:  # noqa: N804
        """Check that the states add up to the topics.

        Returns:
            PartCount: The model.

        Raises:
            SEPartCountUnbalanced: If the counts of the states do not sum to the topics.
        """
        counted = self.answered + self.proposed + self.open + self.not_applicable + self.to_do
        if counted != self.topics:
            raise SEPartCountUnbalanced(
                f"Invalid counts: {counted} states for {self.topics} topics.",
                "Must add up to the number of topics.",
            )
        return self
