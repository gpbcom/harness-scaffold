from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.drawing.fact.exception import (
    SEDrawnFactInvalidSection,
    SEDrawnFactInvalidSource,
    SEDrawnFactInvalidText,
)


class DrawnFact(BaseModel):
    """One fact drawn from the code, for a section of a page.

    Attributes:
        section (str): The title of a section of the template, without ``## ``.
        text (str): The fact, on one line, line breaks folded to one space.
        source (Optional[str]): The specification or decision ID that states the fact.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    section: str = Field(description="The title of a section of the template, without the hashes.")
    text: str = Field(description="The fact, on one line.")
    source: Optional[str] = Field(default=None, description="The specification or decision ID that states the fact.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("section", mode="before")
    def validate_section(cls, value: JsonValue) -> str:
        """Check that ``section`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped section.

        Raises:
            SEDrawnFactInvalidSection: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEDrawnFactInvalidSection(f"Invalid section: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a non-empty string and fold its line breaks.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text on one line.

        Raises:
            SEDrawnFactInvalidText: If the value is no string or is empty.
        """
        text = " ".join(value.split()) if isinstance(value, str) else ""
        if not text:
            raise SEDrawnFactInvalidText(f"Invalid text: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> Optional[str]:
        """Check that ``source`` is absent or a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped source, or ``None``.

        Raises:
            SEDrawnFactInvalidSource: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEDrawnFactInvalidSource(f"Invalid source: {value!r}.", "Must be a non-empty string.")
        return text
