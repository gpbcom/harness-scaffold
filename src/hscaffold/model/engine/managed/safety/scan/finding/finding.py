from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.safety.scan.enums import SafetyScanKind
from hscaffold.model.engine.managed.safety.scan.finding.exception import (
    SESafetyScanFindingInvalidCheck,
    SESafetyScanFindingInvalidKind,
    SESafetyScanFindingInvalidLine,
    SESafetyScanFindingInvalidPath,
    SESafetyScanFindingInvalidWhat,
)


class SafetyScanFinding(BaseModel):
    """One thing in a skill or a hook that looks fishy, before the file is written.

    Attributes:
        LINE_MIN (ClassVar[int]): The smallest line number.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        path (str): The scanned file's relative path, with ``/``.
        line (int): The line of the finding, from 1.
        kind (SafetyScanKind): What the finding looks like.
        check (str): The name of the pattern that matched.
        what (str): A description of what looks fishy, never the matched text.
    """

    LINE_MIN: ClassVar[int] = 1

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    path: str = Field(default=None, description="The scanned file's relative path, with /.")  # type: ignore[assignment]
    line: int = Field(default=None, description="The line of the finding, from 1.")  # type: ignore[assignment]
    kind: SafetyScanKind = Field(default=None, description="What the finding looks like.")  # type: ignore[assignment]
    check: str = Field(default=None, description="The name of the pattern that matched.")  # type: ignore[assignment]
    what: str = Field(default=None, description="A description of what looks fishy, never the matched text.")  # type: ignore[assignment]

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def location(self) -> str:
        """Join the path and the line.

        Returns:
            str: The location, as ``<path>:<line>``.
        """
        return f"{self.path}:{self.line}"

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a safe relative path with ``/`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SESafetyScanFindingInvalidPath: If the value is no string, is empty, is absolute, holds a backslash or
                a colon, or holds an empty, ``.`` or ``..`` segment.
        """
        if (
            not isinstance(value, str)
            or not value.strip()
            or value.strip().startswith("/")
            or "\\" in value
            or ":" in value
            or any(segment in ("", ".", "..") for segment in value.strip().split("/"))
        ):
            raise SESafetyScanFindingInvalidPath(
                f"Invalid path: {value!r}.", "Must be a relative path with / and no empty, . or .. segment."
            )
        return value.strip()

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer from ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line.

        Raises:
            SESafetyScanFindingInvalidLine: If the value is no integer or is below ``LINE_MIN``.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SESafetyScanFindingInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer from {cls.LINE_MIN}."
            )
        return value

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> SafetyScanKind:
        """Check that ``kind`` is a safety scan kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            SafetyScanKind: The kind.

        Raises:
            SESafetyScanFindingInvalidKind: If the value is no safety scan kind.
        """
        if isinstance(value, SafetyScanKind):
            return value
        allowed = [kind.value for kind in SafetyScanKind]
        if isinstance(value, str) and value in allowed:
            return SafetyScanKind(value)
        raise SESafetyScanFindingInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("check", mode="before")
    def validate_check(cls, value: JsonValue) -> str:
        """Check that ``check`` is a non-empty string without whitespace and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped check name.

        Raises:
            SESafetyScanFindingInvalidCheck: If the value is no string, is empty or holds whitespace.
        """
        if not isinstance(value, str) or not value.strip() or re.search(r"\s", value.strip()):
            raise SESafetyScanFindingInvalidCheck(
                f"Invalid check: {value!r}.", "Must be a non-empty string without whitespace."
            )
        return value.strip()

    @field_validator("what", mode="before")
    def validate_what(cls, value: JsonValue) -> str:
        """Check that ``what`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped description.

        Raises:
            SESafetyScanFindingInvalidWhat: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SESafetyScanFindingInvalidWhat(f"Invalid what: {value!r}.", "Must be a non-empty string.")
        return value.strip()
