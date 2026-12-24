from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.model.module.qa.verdict.count.exception import (
    SEFindingCountInvalidCount,
    SEFindingCountInvalidKind,
    SEFindingCountInvalidRating,
)


class FindingCount(BaseModel):
    """The number of findings of one kind and rating.

    Attributes:
        COUNT_MIN (ClassVar[int]): The smallest count.
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        kind (FindingKind): The kind of the findings.
        rating (str): The severity, impact or unrated key the findings are counted under.
        count (int): The number of findings.
    """

    COUNT_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: FindingKind = Field(description="The kind of the findings.")
    rating: str = Field(description="The rating the findings are counted under.")
    count: int = Field(description="The number of findings.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> FindingKind:
        """Check that ``kind`` is a finding kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            FindingKind: The kind.

        Raises:
            SEFindingCountInvalidKind: If the value is no finding kind.
        """
        if isinstance(value, str) and value in {member.value for member in FindingKind}:
            return FindingKind(value)
        allowed = ", ".join(member.value for member in FindingKind)
        raise SEFindingCountInvalidKind(
            f"Invalid kind: {value!r}.",  # noqa: E501
            f"Must be one of {allowed}.",
        )

    @field_validator("rating", mode="before")
    def validate_rating(cls, value: JsonValue) -> str:
        """Check that ``rating`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped rating.

        Raises:
            SEFindingCountInvalidRating: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEFindingCountInvalidRating(
                f"Invalid rating: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("count", mode="before")
    def validate_count(cls, value: JsonValue) -> int:
        """Check that ``count`` is an integer of at least ``COUNT_MIN``, never a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The count.

        Raises:
            SEFindingCountInvalidCount: If the value is no integer of at least ``COUNT_MIN``.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.COUNT_MIN:
            raise SEFindingCountInvalidCount(
                f"Invalid count: {value!r}.",  # noqa: E501
                f"Must be an integer of at least {cls.COUNT_MIN}.",
            )
        return value
