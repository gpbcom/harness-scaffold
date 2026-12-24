from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.change.text.exception import (
    SESpecChangeTextInvalidPath,
    SESpecChangeTextInvalidText,
)


class SpecChangeText(BaseModel):
    """The text one file of the specifications would have once a change is applied.

    Attributes:
        path (Path): The file, absolute.
        text (str): The whole new text of the file, kept byte for byte.

    Notes:
        - The path validator returns a string, the only form a ``Path`` field accepts when read from JSON.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: Path = Field(description="The file, absolute.")
    text: str = Field(description="The whole new text of the file, kept byte for byte.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is an absolute path, a string being stripped first.

        Args:
            value (JsonValue): The raw input, or a ``Path``.

        Returns:
            str: The path as a string, which the field turns into a ``Path``.

        Raises:
            SESpecChangeTextInvalidPath: If the value is no path or string, is empty or is not absolute.
        """
        if isinstance(value, str):
            path = Path(value.strip())
        elif isinstance(value, Path):
            path = value
        else:
            path = Path()
        if not path.is_absolute():
            raise SESpecChangeTextInvalidPath(f"Invalid path: {value!r}.", "Must be an absolute path.")
        return str(path)

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a string, which is not stripped.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text as given.

        Raises:
            SESpecChangeTextInvalidText: If the value is no string.
        """
        if not isinstance(value, str):
            raise SESpecChangeTextInvalidText(f"Invalid text: {type(value).__name__}.", "Must be a string.")
        return value
