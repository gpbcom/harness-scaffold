from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.ticket.review.enums import FindingSeverity
from hscaffold.model.module.ticket.review.finding.exception import (
    SEReviewFindingInvalidFile,
    SEReviewFindingInvalidLens,
    SEReviewFindingInvalidLine,
    SEReviewFindingInvalidSeverity,
    SEReviewFindingInvalidText,
    SEReviewFindingLineWithoutFile,
)


class ReviewFinding(BaseModel):
    """One finding of a review, blocking or follow-up, naming its lens (UC-F5-06).

    Attributes:
        LINE_MIN (int): The smallest line number.
        LENS_DEFAULT (str): The lens used when none is given.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        lens (str): The lens of the review the finding comes from.
        severity (FindingSeverity): Whether the finding is blocking or a follow-up.
        file (Optional[str]): The relative POSIX path of the file at fault.
        line (Optional[int]): The line at fault, from 1, only with a file.
        text (str): What is wrong.
    """

    LINE_MIN: ClassVar[int] = 1
    LENS_DEFAULT: ClassVar[str] = "specifications"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    lens: str = Field(default=LENS_DEFAULT, description="The lens of the review the finding comes from.")
    severity: FindingSeverity = Field(description="Whether the finding is blocking or a follow-up.")
    file: Optional[str] = Field(default=None, description="The relative POSIX path of the file at fault.")
    line: Optional[int] = Field(default=None, description="The line at fault, from 1, only with a file.")
    text: str = Field(description="What is wrong.")

    @field_validator("lens", mode="before")
    def validate_lens(cls, value: Optional[JsonValue]) -> str:
        """Check that ``lens`` is a non-empty string, strip it, and turn ``None`` into the default.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            str: The stripped lens, or ``LENS_DEFAULT``.

        Raises:
            SEReviewFindingInvalidLens: If the value is no non-empty string.
        """
        if value is None:
            return cls.LENS_DEFAULT
        if not isinstance(value, str) or not value.strip():
            raise SEReviewFindingInvalidLens(f"Invalid lens: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("severity", mode="before")
    def validate_severity(cls, value: JsonValue) -> FindingSeverity:
        """Check that ``severity`` is a ``FindingSeverity`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            FindingSeverity: The severity.

        Raises:
            SEReviewFindingInvalidSeverity: If the value is neither.
        """
        if isinstance(value, FindingSeverity):
            return value
        if isinstance(value, str) and value in {member.value for member in FindingSeverity}:
            return FindingSeverity(value)
        raise SEReviewFindingInvalidSeverity(
            f"Invalid severity: {value!r}.",
            "Must be one of " + ", ".join(member.value for member in FindingSeverity) + ".",
        )

    @field_validator("file", mode="before")
    def validate_file(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``file`` is a relative path, write it with ``/``, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped path with forward slashes, or ``None``.

        Raises:
            SEReviewFindingInvalidFile: If the value is no relative path.
        """
        if value is None:
            return None
        if isinstance(value, str):
            path = value.strip().replace("\\", "/")
            if RelativePath().is_relative(path):
                return path
        raise SEReviewFindingInvalidFile(f"Invalid file: {value!r}.", "Must be a relative path.")

    @field_validator("line", mode="before")
    def validate_line(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that ``line`` is an integer of at least ``LINE_MIN``, never a boolean, and keep ``None``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[int]: The line, or ``None``.

        Raises:
            SEReviewFindingInvalidLine: If the value is no integer of at least ``LINE_MIN``.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEReviewFindingInvalidLine(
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
            SEReviewFindingInvalidText: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEReviewFindingInvalidText(f"Invalid text: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @model_validator(mode="after")
    def validate_line_has_file(self) -> ReviewFinding:  # noqa: N804
        """Check that a ``line`` comes with a ``file``.

        Returns:
            ReviewFinding: The model, unchanged.

        Raises:
            SEReviewFindingLineWithoutFile: If a line is given with no file.
        """
        if self.line is not None and self.file is None:
            raise SEReviewFindingLineWithoutFile(f"Invalid line: {self.line!r} has no file.", "Give the file too.")
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def blocking(self) -> bool:
        """Tell whether the finding is blocking.

        Returns:
            bool: True when the severity is ``BLOCKING``.
        """
        return self.severity is FindingSeverity.BLOCKING
