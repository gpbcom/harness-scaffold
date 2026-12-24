from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.pack.snapshot.exception import (
    SERulePackSnapshotInvalidContent,
    SERulePackSnapshotInvalidPath,
)


class RulePackSnapshot(BaseModel):
    """One file as it was before a rule pack changed it.

    Attributes:
        path (Path): The file.
        content (Optional[bytes]): Its bytes, ``None`` when the file was absent.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: Path = Field(description="The file.")
    content: Optional[bytes] = Field(default=None, description="Its bytes, None when the file was absent.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: Union[JsonValue, Path]) -> Path:
        """Check that ``path`` is a path or a non-blank string.

        Args:
            value (Union[JsonValue, Path]): The raw input.

        Returns:
            Path: The path, a string being stripped first.

        Raises:
            SERulePackSnapshotInvalidPath: If the value is no path and no string, or is blank.
        """
        if isinstance(value, Path):
            return value
        if not isinstance(value, str) or not value.strip():
            raise SERulePackSnapshotInvalidPath(f"Invalid path: {value!r}.", "Must be a path or a non-empty string.")
        return Path(value.strip())

    @field_validator("content", mode="before")
    def validate_content(cls, value: Union[JsonValue, bytes]) -> Optional[bytes]:
        """Check that ``content`` is bytes, ``None`` staying ``None``.

        Args:
            value (Union[JsonValue, bytes]): The raw input.

        Returns:
            Optional[bytes]: The bytes, untouched, or ``None``.

        Raises:
            SERulePackSnapshotInvalidContent: If the value is neither bytes nor ``None``.
        """
        if value is None or isinstance(value, bytes):
            return value
        raise SERulePackSnapshotInvalidContent(f"Invalid content: a {type(value).__name__}.", "Must be bytes or None.")
