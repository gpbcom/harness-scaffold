from __future__ import annotations

# Standard library imports
import re
from datetime import date
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.ticket.schedule.wait.exception import (
    SEFieldWaitEndBeforeStart,
    SEFieldWaitInvalidAfter,
    SEFieldWaitInvalidEnd,
    SEFieldWaitInvalidStart,
)


class FieldWait(BaseModel):
    """The external item a ticket only exists after, and its days (REQ-T04-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        DATE_PATTERN (ClassVar[str]): The shape of a day, as ``2027-01-04``.
        after (str): The external item waited for.
        start (str): The first day of the wait.
        end (str): The last day of the wait.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    DATE_PATTERN: ClassVar[str] = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"

    after: str = Field(description="The external item waited for.")
    start: str = Field(description="The first day of the wait, as YYYY-MM-DD.")
    end: str = Field(description="The last day of the wait, as YYYY-MM-DD.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("after", mode="before")
    def validate_after(cls, value: JsonValue) -> str:
        """Check that ``after`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped item.

        Raises:
            SEFieldWaitInvalidAfter: If the value is no non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEFieldWaitInvalidAfter(
                f"Invalid after: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return text

    @field_validator("start", mode="before")
    def validate_start(cls, value: JsonValue) -> str:
        """Check that ``start`` is a day and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped day.

        Raises:
            SEFieldWaitInvalidStart: If the value is no day written as YYYY-MM-DD.
        """
        text = value.strip() if isinstance(value, str) else ""
        try:
            date.fromisoformat(text)
        except ValueError as error:
            raise SEFieldWaitInvalidStart(
                f"Invalid start: {value!r}.",  # noqa: E501
                "Must be a date as YYYY-MM-DD.",
            ) from error
        if not re.fullmatch(cls.DATE_PATTERN, text):
            raise SEFieldWaitInvalidStart(
                f"Invalid start: {value!r}.",  # noqa: E501
                "Must be a date as YYYY-MM-DD.",
            )
        return text

    @field_validator("end", mode="before")
    def validate_end(cls, value: JsonValue) -> str:
        """Check that ``end`` is a day and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped day.

        Raises:
            SEFieldWaitInvalidEnd: If the value is no day written as YYYY-MM-DD.
        """
        text = value.strip() if isinstance(value, str) else ""
        try:
            date.fromisoformat(text)
        except ValueError as error:
            raise SEFieldWaitInvalidEnd(
                f"Invalid end: {value!r}.",  # noqa: E501
                "Must be a date as YYYY-MM-DD.",
            ) from error
        if not re.fullmatch(cls.DATE_PATTERN, text):
            raise SEFieldWaitInvalidEnd(
                f"Invalid end: {value!r}.",  # noqa: E501
                "Must be a date as YYYY-MM-DD.",
            )
        return text

    @model_validator(mode="after")
    def validate_order(self) -> FieldWait:  # noqa: N804
        """Check that the wait does not end before it starts.

        Returns:
            FieldWait: The wait.

        Raises:
            SEFieldWaitEndBeforeStart: If ``end`` is before ``start``.
        """
        if date.fromisoformat(self.end) < date.fromisoformat(self.start):
            raise SEFieldWaitEndBeforeStart(
                f"The field wait ends on {self.end}, before it starts on {self.start}.",  # noqa: E501
                "Give an end on or after the start.",
            )
        return self
