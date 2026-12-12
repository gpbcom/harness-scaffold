from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.rules.enforcers.exceptions import (
    SEEnforcerInvalidKind,
    SEEnforcerInvalidPath,
    SEEnforcerInvalidWhat,
)
from hscaffold.models.rules.enums import EnforcerKind


class Enforcer(BaseModel):
    """One thing that enforces a rule: its kind, its path and what it does.

    Attributes:
        kind (EnforcerKind): The kind of enforcer.
        path (str): The enforcer's path, relative to the repository, with forward slashes.
        what (str): What the enforcer does, on one line.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: EnforcerKind = Field(description="The kind of enforcer.")
    path: str = Field(description="The enforcer's path, relative to the repository, with forward slashes.")
    what: str = Field(description="What the enforcer does, on one line.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> EnforcerKind:
        """Check that ``kind`` is an enforcer kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            EnforcerKind: The kind.

        Raises:
            SEEnforcerInvalidKind: If the value is no kind.
        """
        if isinstance(value, EnforcerKind):
            return value
        allowed = [kind.value for kind in EnforcerKind]
        if isinstance(value, str) and value in allowed:
            return EnforcerKind(value)
        raise SEEnforcerInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative path, strip it and use forward slashes.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The path.

        Raises:
            SEEnforcerInvalidPath: If the value is no string, is empty, is absolute, holds a drive letter or has a
                ``..`` segment.
        """
        text = value.strip().replace("\\", "/") if isinstance(value, str) else ""
        drive = len(text) >= 2 and text[0].isascii() and text[0].isalpha() and text[1] == ":"
        if not text or text.startswith("/") or drive or ".." in text.split("/"):
            raise SEEnforcerInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be a non-empty path relative to the repository, with no drive letter and no '..' segment.",
            )
        return text

    @field_validator("what", mode="before")
    def validate_what(cls, value: JsonValue) -> str:
        """Check that ``what`` is one non-empty line and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEEnforcerInvalidWhat: If the value is no string, is empty or holds several lines.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or "\n" in text or "\r" in text:
            raise SEEnforcerInvalidWhat(f"Invalid what: {value!r}.", "Must be a non-empty string on one line.")
        return text
