from __future__ import annotations

# Standard library imports
from math import isfinite
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.release.suite.exception import (
    SESuiteResultInvalidCount,
    SESuiteResultInvalidName,
    SESuiteResultInvalidTime,
)


class SuiteResult(BaseModel):
    """The result of one test suite of a release (E-F6-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads kebab-case aliases and field names.
        REQUIRED (ClassVar[List[str]]): The fields that have no default.
        name (str): The name of the suite.
        passed (int): The number of tests that passed.
        failed (int): The number of tests that failed.
        skipped (int): The number of tests that were skipped.
        time_s (float): The duration of the suite, in seconds.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=False,
    )

    REQUIRED: ClassVar[List[str]] = ["name"]

    name: str = Field(description="The name of the suite.")
    passed: int = Field(default=0, description="The number of tests that passed.")
    failed: int = Field(default=0, description="The number of tests that failed.")
    skipped: int = Field(default=0, description="The number of tests that were skipped.")
    time_s: float = Field(default=0.0, description="The duration of the suite, in seconds.")

    @model_validator(mode="before")
    def validate_required(cls, data: JsonValue) -> JsonValue:
        """Give a missing required field the value ``None``, so that its own validator refuses it.

        Args:
            data (JsonValue): The raw input.

        Returns:
            JsonValue: The input, with each missing required field set to ``None``.
        """
        if not isinstance(data, dict):
            return data
        return {**{name: None for name in cls.REQUIRED}, **data}

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SESuiteResultInvalidName: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SESuiteResultInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("passed", "failed", "skipped", mode="before")
    def validate_count(cls, value: JsonValue) -> int:
        """Check that a count is an integer of at least 0, ``None`` giving 0.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The count.

        Raises:
            SESuiteResultInvalidCount: If the value is a bool, no integer, or below 0.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SESuiteResultInvalidCount(f"Invalid count: {value!r}.", "Must be an integer of at least 0.")
        return value

    @field_validator("time_s", mode="before")
    def validate_time_s(cls, value: JsonValue) -> float:
        """Check that ``time_s`` is a finite number of at least 0, ``None`` giving 0.

        Args:
            value (JsonValue): The raw input.

        Returns:
            float: The duration in seconds.

        Raises:
            SESuiteResultInvalidTime: If the value is a bool, no number, or below 0.
        """
        if value is None:
            return 0.0
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or value < 0:
            raise SESuiteResultInvalidTime(f"Invalid time_s: {value!r}.", "Must be a number of at least 0.")
        return float(value)
