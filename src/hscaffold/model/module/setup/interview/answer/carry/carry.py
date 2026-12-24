from __future__ import annotations

# Standard library imports
from typing import List, Union

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.interview.answer.carry.exception import (
    SEAnswerCarryInvalidKey,
    SEAnswerCarryInvalidValue,
)
from hscaffold.model.module.setup.interview.model import InterviewModel


class AnswerCarry(InterviewModel):
    """One key of harness.yaml that the interview's answers carry.

    Attributes:
        key (str): The dotted key of harness.yaml, with no whitespace.
        value (Union[str, List[str]]): The value of the key, a list of values for a list section.
    """

    key: str = Field(description="The dotted key of harness.yaml.")
    value: Union[str, List[str]] = Field(description="The value of the key, a list for a list section.")

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check that ``key`` is a non-empty string with no whitespace, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped key.

        Raises:
            SEAnswerCarryInvalidKey: If the value is no string or is empty or holds whitespace.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or any(char.isspace() for char in text):
            raise SEAnswerCarryInvalidKey(f"Invalid key: {value!r}.", "Must be a non-empty string with no whitespace.")
        return text

    @field_validator("value", mode="before")
    def validate_value(cls, value: JsonValue) -> Union[str, List[str]]:
        """Check that ``value`` is a non-empty string or a non-empty list of them, and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Union[str, List[str]]: The stripped text, or the stripped texts in order.

        Raises:
            SEAnswerCarryInvalidValue: If the value is neither.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        if isinstance(value, list):
            entries = [item.strip() for item in value if isinstance(item, str) and item.strip()]
            if entries and len(entries) == len(value):
                return entries
        raise SEAnswerCarryInvalidValue(
            f"Invalid value: {value!r}.", "Must be a non-empty string or a non-empty list of them."
        )
