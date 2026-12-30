from __future__ import annotations

# Standard library imports
import datetime
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.lesson.enums import LessonStatus
from hscaffold.model.module.rule.lesson.exception import (
    SELessonInvalidCause,
    SELessonInvalidDate,
    SELessonInvalidFix,
    SELessonInvalidNumber,
    SELessonInvalidRules,
    SELessonInvalidSeen,
    SELessonInvalidStatus,
    SELessonInvalidTests,
    SELessonInvalidTitle,
    SELessonInvalidWhat,
)


class Lesson(BaseModel):
    """One lesson of the lessons page.

    Attributes:
        NUMBER_MIN (ClassVar[int]): The smallest lesson number.
        number (int): The number of the lesson.
        title (str): The one-line title.
        date (str): The day of the lesson, written ``YYYY-MM-DD``.
        status (LessonStatus): Where the lesson stands.
        seen (str): Where the gap was seen.
        what (str): What happened.
        cause (str): Why it happened.
        fix (str): The fix, empty when there is none.
        tests (List[str]): The tests that prove the fix.
        rules (List[str]): The rules the lesson concerns.
    """

    NUMBER_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    number: int = Field(description="The number of the lesson.")
    title: str = Field(description="The one-line title.")
    date: str = Field(description="The day of the lesson, written YYYY-MM-DD.")
    status: LessonStatus = Field(default=LessonStatus.OPEN, description="Where the lesson stands.")
    seen: str = Field(description="Where the gap was seen.")
    what: str = Field(description="What happened.")
    cause: str = Field(description="Why it happened.")
    fix: str = Field(default="", description="The fix, empty when there is none.")
    tests: List[str] = Field(default_factory=list, description="The tests that prove the fix.")
    rules: List[str] = Field(default_factory=list, description="The rules the lesson concerns.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("number", mode="before")
    def validate_number(cls, value: JsonValue) -> int:
        """Check that ``number`` is an integer of at least ``NUMBER_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SELessonInvalidNumber: If the value is a boolean, no integer or below ``NUMBER_MIN``.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.NUMBER_MIN:
            raise SELessonInvalidNumber(
                f"Invalid number: {value!r}.", f"Must be an integer of at least {cls.NUMBER_MIN}."
            )
        return value

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is one non-empty line without ``|`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped title.

        Raises:
            SELessonInvalidTitle: If the value is no string, is empty, holds several lines or a ``|``.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or len(text.splitlines()) > 1 or "|" in text:
            raise SELessonInvalidTitle(f"Invalid title: {value!r}.", "Must be one non-empty line without '|'.")
        return text

    @field_validator("date", mode="before")
    def validate_date(cls, value: JsonValue) -> str:
        """Check that ``date`` is a real calendar day written ``YYYY-MM-DD`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The day.

        Raises:
            SELessonInvalidDate: If the value is no string, is no real day or is written another way.
        """
        text = value.strip() if isinstance(value, str) else ""
        try:
            written = datetime.date.fromisoformat(text).isoformat()
        except ValueError as error:
            raise SELessonInvalidDate(f"Invalid date: {value!r}.", "Must be a real day written YYYY-MM-DD.") from error
        if written != text:
            raise SELessonInvalidDate(f"Invalid date: {value!r}.", "Must be a real day written YYYY-MM-DD.")
        return text

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> LessonStatus:
        """Check that ``status`` is a lesson status or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            LessonStatus: The status, ``OPEN`` for ``None``.

        Raises:
            SELessonInvalidStatus: If the value is no status.
        """
        if value is None:
            return LessonStatus.OPEN
        if isinstance(value, LessonStatus):
            return value
        allowed = [status.value for status in LessonStatus]
        if isinstance(value, str) and value in allowed:
            return LessonStatus(value)
        raise SELessonInvalidStatus(f"Invalid status: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("seen", mode="before")
    def validate_seen(cls, value: JsonValue) -> str:
        """Check that ``seen`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SELessonInvalidSeen: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SELessonInvalidSeen(f"Invalid seen: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("what", mode="before")
    def validate_what(cls, value: JsonValue) -> str:
        """Check that ``what`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SELessonInvalidWhat: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SELessonInvalidWhat(f"Invalid what: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("cause", mode="before")
    def validate_cause(cls, value: JsonValue) -> str:
        """Check that ``cause`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SELessonInvalidCause: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SELessonInvalidCause(f"Invalid cause: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("fix", mode="before")
    def validate_fix(cls, value: JsonValue) -> str:
        """Check that ``fix`` is a string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped fix, empty for ``None``.

        Raises:
            SELessonInvalidFix: If the value is no string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SELessonInvalidFix(f"Invalid fix: {value!r}.", "Must be a string.")
        return value.strip()

    @field_validator("tests", mode="before")
    def validate_tests(cls, value: JsonValue) -> List[str]:
        """Check that ``tests`` is a list of non-empty strings without backticks and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items, empty for ``None``.

        Raises:
            SELessonInvalidTests: If the value is no list, or an item is no string, is empty or holds a backtick.
        """
        if value is None:
            return []
        items = value if isinstance(value, list) else [None]
        texts = [item.strip() if isinstance(item, str) else "" for item in items]
        if any(not text or "`" in text for text in texts):
            raise SELessonInvalidTests(
                f"Invalid tests: {value!r}.", "Must be a list of non-empty strings without backticks."
            )
        return texts

    @field_validator("rules", mode="before")
    def validate_rules(cls, value: JsonValue) -> List[str]:
        """Check that ``rules`` is a list of non-empty strings without backticks and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items, empty for ``None``.

        Raises:
            SELessonInvalidRules: If the value is no list, or an item is no string, is empty or holds a backtick.
        """
        if value is None:
            return []
        items = value if isinstance(value, list) else [None]
        texts = [item.strip() if isinstance(item, str) else "" for item in items]
        if any(not text or "`" in text for text in texts):
            raise SELessonInvalidRules(
                f"Invalid rules: {value!r}.", "Must be a list of non-empty strings without backticks."
            )
        return texts

    @property
    def ident(self) -> str:
        """Return the identifier of the lesson.

        Returns:
            str: ``L-`` followed by the number on two digits at least.
        """
        return f"L-{self.number:02d}"
