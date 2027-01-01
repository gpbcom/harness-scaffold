from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.entry.count.exception import (
    SECountEntryInvalidCount,
    SECountEntryInvalidKey,
)


class CountEntry(BaseModel):
    """One named count, where a model would otherwise hold a dictionary (D66).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        COUNT_MIN (ClassVar[int]): The lowest count.
        key (str): The name of the entry, never empty.
        count (int): The number counted.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    COUNT_MIN: ClassVar[int] = 0

    key: str = Field(description="The name of the entry.")
    count: int = Field(description="The number counted under the name.")

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check that ``key`` is a non-empty string, kept as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The key, never stripped.

        Raises:
            SECountEntryInvalidKey: If the value is no string or is empty.
        """
        if isinstance(value, str) and value:
            return value
        raise SECountEntryInvalidKey(
            f"Invalid key: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    @field_validator("count", mode="before")
    def validate_count(cls, value: JsonValue) -> int:
        """Check that ``count`` is a whole number of at least ``COUNT_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The count.

        Raises:
            SECountEntryInvalidCount: If the value is a bool, is no whole number or is below ``COUNT_MIN``.
        """
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.COUNT_MIN:
            return value
        raise SECountEntryInvalidCount(
            f"Invalid count: {value!r}.",  # noqa: E501
            f"Must be a whole number of at least {cls.COUNT_MIN}.",
        )
