from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.spec.clarification.edit.exception import (
    SEClarificationEditInvalidAfter,
    SEClarificationEditInvalidBefore,
    SEClarificationEditInvalidLine,
    SEClarificationEditInvalidPage,
    SEClarificationEditUnchanged,
)


class ClarificationEdit(BaseModel):
    """The replacement of one line of one page.

    Attributes:
        LINE_MIN (ClassVar[int]): The smallest line number.
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        page (str): The path of the page, relative to the specifications folder, with ``/``.
        line (int): The line replaced, from ``LINE_MIN``.
        before (str): The exact line, kept as it is.
        after (str): The text that replaces it, kept as it is.
    """

    LINE_MIN: ClassVar[int] = 1
    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    page: str = Field(description="The path of the page, relative to the specifications folder.")
    line: int = Field(description="The line of the page the edit replaces.")
    before: str = Field(description="The exact line, kept as it is.")
    after: str = Field(description="The text that replaces the line, kept as it is.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("page", mode="before")
    def validate_page(cls, value: JsonValue) -> str:
        """Check that ``page`` is a relative path inside the specifications folder and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEClarificationEditInvalidPage: If the value is not a relative path.
        """
        text = value.strip() if isinstance(value, str) else ""
        if (
            not text
            or "\\" in text
            or text.startswith(cls.PATH_SEPARATOR)
            or re.match(cls.DRIVE_PATTERN, text)
            or any(segment in ("", ".", "..") for segment in text.split(cls.PATH_SEPARATOR))
        ):
            raise SEClarificationEditInvalidPage(
                f"Invalid page: {value!r}.",
                "Must be a relative path with forward slashes that stays inside the specifications folder.",
            )
        return text

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer from ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SEClarificationEditInvalidLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEClarificationEditInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("before", mode="before")
    def validate_before(cls, value: JsonValue) -> str:
        """Check that ``before`` is a string of one line and keep it as it is.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The line, unchanged.

        Raises:
            SEClarificationEditInvalidBefore: If the value is no string or holds a line break.
        """
        if not isinstance(value, str) or "\r" in value or "\n" in value:
            raise SEClarificationEditInvalidBefore(f"Invalid before: {value!r}.", "Must be a single line of text.")
        return value

    @field_validator("after", mode="before")
    def validate_after(cls, value: JsonValue) -> str:
        """Check that ``after`` is a string without carriage return and keep it as it is.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text, unchanged.

        Raises:
            SEClarificationEditInvalidAfter: If the value is no string or holds a carriage return.
        """
        if not isinstance(value, str) or "\r" in value:
            raise SEClarificationEditInvalidAfter(
                f"Invalid after: {value!r}.", "Must be a text without carriage return."
            )
        return value

    @model_validator(mode="after")
    def validate_changed(self) -> ClarificationEdit:  # noqa: N804
        """Check that the edit changes its line.

        Returns:
            ClarificationEdit: The edit.

        Raises:
            SEClarificationEditUnchanged: If ``after`` equals ``before``.
        """
        if self.after == self.before:
            raise SEClarificationEditUnchanged(
                f"Invalid edit of line {self.line}.", "Must replace the line with a different text."
            )
        return self
