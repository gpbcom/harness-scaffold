from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.ticket.done.failure.exception import (
    SEDoneFailureInvalidFile,
    SEDoneFailureInvalidLine,
    SEDoneFailureInvalidMessage,
    SEDoneFailureLineWithoutFile,
)


class DoneFailure(BaseModel):
    """One failure of a check of the done check, with its file and line when it has them (UC-F5-05).

    Attributes:
        LINE_MIN (int): The smallest line number.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        file (Optional[str]): The relative POSIX path of the file at fault.
        line (Optional[int]): The line at fault, from 1, only with a file.
        message (str): What is wrong.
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

    file: Optional[str] = Field(default=None, description="The relative POSIX path of the file at fault.")
    line: Optional[int] = Field(default=None, description="The line at fault, from 1, only with a file.")
    message: str = Field(description="What is wrong.")

    @field_validator("file", mode="before")
    def validate_file(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``file`` is a relative POSIX path, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None``.

        Raises:
            SEDoneFailureInvalidFile: If the value is no relative POSIX path.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not RelativePath().is_relative(value):
            raise SEDoneFailureInvalidFile(f"Invalid file: {value!r}.", "Must be a relative POSIX path.")
        return value.strip()

    @field_validator("line", mode="before")
    def validate_line(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that ``line`` is an integer of at least ``LINE_MIN``, never a boolean, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[int]: The line, or ``None``.

        Raises:
            SEDoneFailureInvalidLine: If the value is no integer of at least ``LINE_MIN``.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEDoneFailureInvalidLine(
                f"Invalid line: {value!r}.",
                f"Must be an integer of at least {cls.LINE_MIN}.",
            )
        return value

    @field_validator("message", mode="before")
    def validate_message(cls, value: JsonValue) -> str:
        """Check that ``message`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped message.

        Raises:
            SEDoneFailureInvalidMessage: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDoneFailureInvalidMessage(f"Invalid message: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @model_validator(mode="after")
    def validate_line_has_file(self) -> DoneFailure:  # noqa: N804
        """Check that a ``line`` comes with a ``file``.

        Returns:
            DoneFailure: The model, unchanged.

        Raises:
            SEDoneFailureLineWithoutFile: If a line is given with no file.
        """
        if self.line is not None and self.file is None:
            raise SEDoneFailureLineWithoutFile(f"Invalid line: {self.line!r} has no file.", "Give the file too.")
        return self
