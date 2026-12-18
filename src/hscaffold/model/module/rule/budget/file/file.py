from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.budget.file.exception import SEBudgetFileInvalidPath, SEBudgetFileInvalidSizeBytes


class BudgetFile(BaseModel):
    """One file that every session loads, with its size.

    Attributes:
        SIZE_BYTES_MIN (ClassVar[int]): The smallest size, in bytes.
        path (str): The project-relative POSIX path of the file.
        size_bytes (int): The size in UTF-8 bytes, with LF line ends.
    """

    SIZE_BYTES_MIN: ClassVar[int] = 0

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="The project-relative POSIX path of the file.")
    size_bytes: int = Field(description="The size in UTF-8 bytes, with LF line ends.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a non-empty path, strip it and use forward slashes.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The POSIX path.

        Raises:
            SEBudgetFileInvalidPath: If the value is no string or is blank.
        """
        text = value.strip().replace("\\", "/") if isinstance(value, str) else ""
        if not text:
            raise SEBudgetFileInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty path.")
        return text

    @field_validator("size_bytes", mode="before")
    def validate_size_bytes(cls, value: JsonValue) -> int:
        """Check that ``size_bytes`` is an integer of at least ``SIZE_BYTES_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The size.

        Raises:
            SEBudgetFileInvalidSizeBytes: If the value is a boolean, no integer or below the minimum.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.SIZE_BYTES_MIN:
            raise SEBudgetFileInvalidSizeBytes(
                f"Invalid size_bytes: {value!r}.", f"Must be an integer of at least {cls.SIZE_BYTES_MIN}."
            )
        return value
