from __future__ import annotations

# Standard library imports
import re
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.change.exception import (
    SEFileChangeInvalidKind,
    SEFileChangeInvalidPath,
    SEFileChangeInvalidReason,
)


class FileChange(BaseModel):
    """One managed file an upgrade or an uninstall would touch.

    Attributes:
        path (str): The file's path relative to the scope's root, with ``/``.
        kind (ChangeKind): What would happen to the file.
        reason (Optional[str]): Why the file changes, when it helps the reader.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    path: str = Field(description="The file's path relative to the scope's root, with /.")
    kind: ChangeKind = Field(description="What would happen to the file.")
    reason: Optional[str] = Field(default=None, description="Why the file changes, when it helps the reader.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative path with ``/`` separators and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEFileChangeInvalidPath: If the value is no string, is empty or is not a clean relative path.
        """
        message = "Must be a relative path with / separators and no empty, . or .. segment."
        if not isinstance(value, str):
            raise SEFileChangeInvalidPath(f"Invalid path: {value!r}.", message)
        text = value.strip()
        segments = text.split("/")
        if (
            not text
            or "\\" in text
            or text.startswith("/")
            or re.match(r"^[A-Za-z]:", text)
            or any(segment in ("", ".", "..") for segment in segments)
        ):
            raise SEFileChangeInvalidPath(f"Invalid path: {value!r}.", message)
        return text

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ChangeKind:
        """Check that ``kind`` is a change kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ChangeKind: The kind.

        Raises:
            SEFileChangeInvalidKind: If the value is no change kind.
        """
        if isinstance(value, ChangeKind):
            return value
        allowed = [kind.value for kind in ChangeKind]
        if isinstance(value, str) and value.strip() in allowed:
            return ChangeKind(value.strip())
        raise SEFileChangeInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``reason`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped reason.

        Raises:
            SEFileChangeInvalidReason: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEFileChangeInvalidReason(f"Invalid reason: {value!r}.", "Must be a non-empty string or None.")
        return value.strip()
