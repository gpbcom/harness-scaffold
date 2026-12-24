from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.data.model.section.exception import (
    SEPageSectionInvalidHeading,
    SEPageSectionInvalidLines,
)


class PageSection(BaseModel):
    """The body lines of one heading of an entity page.

    Attributes:
        heading (str): The heading of the section.
        lines (List[str]): The body lines, kept as written, a blank line included.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    heading: str = Field(description="The heading of the section.")
    lines: List[str] = Field(description="The body lines of the section.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("heading", mode="before")
    def validate_heading(cls, value: JsonValue) -> str:
        """Check that ``heading`` is a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped heading.

        Raises:
            SEPageSectionInvalidHeading: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPageSectionInvalidHeading(f"Invalid heading: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("lines", mode="before")
    def validate_lines(cls, value: JsonValue) -> List[str]:
        """Check that ``lines`` is a non-empty list of strings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The lines, as written.

        Raises:
            SEPageSectionInvalidLines: If the value is not a non-empty list of strings.
        """
        if not isinstance(value, list) or not value or not all(isinstance(line, str) for line in value):
            raise SEPageSectionInvalidLines("Invalid lines.", "Must be a non-empty list of strings.")
        return [str(line) for line in value]
