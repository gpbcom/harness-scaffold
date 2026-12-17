from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.override.enums import OverrideMode
from hscaffold.model.engine.managed.override.exception import (
    SEOverrideInvalidContent,
    SEOverrideInvalidMode,
    SEOverrideInvalidPath,
)


class Override(BaseModel):
    """One override: the text that replaces or extends one generated file.

    Attributes:
        path (str): The target's path relative to the scope root, with ``/`` separators.
        mode (OverrideMode): Whether the override replaces or extends the generated text.
        content (str): The text that replaces or extends the generated file, kept as it is.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="The target's path relative to the scope root.")
    mode: OverrideMode = Field(
        default=OverrideMode.REPLACE, description="Whether the override replaces or extends the generated text."
    )
    content: str = Field(description="The text that replaces or extends the generated file.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative path without ``..`` and normalise its separators.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path, with ``/`` separators.

        Raises:
            SEOverrideInvalidPath: If the value is no string, is empty, is absolute or holds a ``..`` segment.
        """
        message = "Must be a non-empty relative path without a '..' segment."
        if not isinstance(value, str):
            raise SEOverrideInvalidPath(f"Invalid path: {value!r}.", message)
        text = value.strip().replace("\\", "/")
        is_drive = len(text) >= 2 and text[0].isalpha() and text[1] == ":"
        if not text or text.startswith("/") or is_drive or ".." in text.split("/"):
            raise SEOverrideInvalidPath(f"Invalid path: {value!r}.", message)
        return text

    @field_validator("mode", mode="before")
    def validate_mode(cls, value: JsonValue) -> OverrideMode:
        """Check that ``mode`` is an override mode or its value, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            OverrideMode: The mode, ``replace`` for ``None``.

        Raises:
            SEOverrideInvalidMode: If the value is no mode.
        """
        if value is None:
            return OverrideMode.REPLACE
        if isinstance(value, OverrideMode):
            return value
        allowed = [mode.value for mode in OverrideMode]
        if isinstance(value, str) and value in allowed:
            return OverrideMode(value)
        raise SEOverrideInvalidMode(f"Invalid mode: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("content", mode="before")
    def validate_content(cls, value: JsonValue) -> str:
        """Check that ``content`` is a string, which may be empty.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The content, unchanged.

        Raises:
            SEOverrideInvalidContent: If the value is no string.
        """
        if not isinstance(value, str):
            raise SEOverrideInvalidContent(f"Invalid content: {value!r}.", "Must be a string.")
        return value
