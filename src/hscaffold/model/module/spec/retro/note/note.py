from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.retro.note.exception import (
    SERetroNoteInvalidSource,
    SERetroNoteInvalidText,
)


class RetroNote(BaseModel):
    """One line a retro-spec agent reports.

    Attributes:
        source (str): The item or the page concerned.
        text (str): What the agent reports, on one line, line breaks folded to one space.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    source: str = Field(description="The item or the page concerned.")
    text: str = Field(description="What the agent reports, on one line.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> str:
        """Check that ``source`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped source.

        Raises:
            SERetroNoteInvalidSource: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERetroNoteInvalidSource(f"Invalid source: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a non-empty string and fold its line breaks.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text on one line.

        Raises:
            SERetroNoteInvalidText: If the value is no string or is empty.
        """
        text = " ".join(value.split()) if isinstance(value, str) else ""
        if not text:
            raise SERetroNoteInvalidText(f"Invalid text: {value!r}.", "Must be a non-empty string.")
        return text
