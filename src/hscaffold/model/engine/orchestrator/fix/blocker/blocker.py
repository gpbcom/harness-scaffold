from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.fix.blocker.exception import (
    SEFixBlockerInvalidCheck,
    SEFixBlockerInvalidFile,
    SEFixBlockerInvalidLine,
    SEFixBlockerInvalidSource,
    SEFixBlockerInvalidText,
    SEFixBlockerLineWithoutFile,
)


class FixBlocker(BaseModel):
    """One blocking problem to route to the owner of its file (REQ-T06-10).

    Attributes:
        LINE_MIN (int): The smallest line number.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        source (str): What raised the problem, ``review`` or the name of a check.
        check (Optional[str]): The check the problem names.
        file (Optional[str]): The relative POSIX path of the file the problem is in.
        line (Optional[int]): The line of the problem in its file.
        text (str): The problem.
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

    source: str = Field(description="What raised the problem, review or the name of a check.")
    check: Optional[str] = Field(default=None, description="The check the problem names.")
    file: Optional[str] = Field(default=None, description="The relative POSIX path of the file of the problem.")
    line: Optional[int] = Field(default=None, description="The line of the problem in its file.")
    text: str = Field(description="The problem.")

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> str:
        """Check that ``source`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped source.

        Raises:
            SEFixBlockerInvalidSource: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEFixBlockerInvalidSource(f"Invalid source: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("check", mode="before")
    def validate_check(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``check`` is a non-empty string, strip it, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped check, or ``None``.

        Raises:
            SEFixBlockerInvalidCheck: If the value is no non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEFixBlockerInvalidCheck(f"Invalid check: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("file", mode="before")
    def validate_file(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``file`` is a relative POSIX path, strip it, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None``.

        Raises:
            SEFixBlockerInvalidFile: If the value is no relative POSIX path.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEFixBlockerInvalidFile(f"Invalid file: {value!r}.", "Must be a non-empty string.")
        path = value.strip()
        segments = path.split("/")
        if path.startswith("/") or "\\" in path or any(segment in {"", ".."} for segment in segments):
            raise SEFixBlockerInvalidFile(
                f"Invalid file: {value!r}.",
                "Must be a relative POSIX path with no empty or '..' segment.",
            )
        return path

    @field_validator("line", mode="before")
    def validate_line(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that ``line`` is an integer of at least ``LINE_MIN``, never a boolean, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[int]: The line, or ``None``.

        Raises:
            SEFixBlockerInvalidLine: If the value is no integer of at least ``LINE_MIN``.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEFixBlockerInvalidLine(
                f"Invalid line: {value!r}.",
                f"Must be an integer of at least {cls.LINE_MIN}.",
            )
        return value

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEFixBlockerInvalidText: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEFixBlockerInvalidText(f"Invalid text: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @model_validator(mode="after")
    def validate_line_and_file(self) -> FixBlocker:  # noqa: N804
        """Check that a line comes with its file.

        Returns:
            FixBlocker: The model, unchanged.

        Raises:
            SEFixBlockerLineWithoutFile: If a line is set with no file.
        """
        if self.line is not None and self.file is None:
            raise SEFixBlockerLineWithoutFile(
                f"Invalid line: {self.line!r} with no file.",
                "Must come with a file.",
            )
        return self
