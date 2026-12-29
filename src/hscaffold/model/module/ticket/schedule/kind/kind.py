from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.schedule.kind.exception import (
    SEAreaKindInvalidKind,
    SEAreaKindInvalidLabel,
    SEAreaKindInvalidPattern,
)


class AreaKind(BaseModel):
    """One kind of area, an entry of ``board-gantt.area-kinds`` (REQ-T04-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        KIND_PATTERN (ClassVar[str]): The shape of a kind, a kebab-case name.
        kind (str): The name of the kind.
        label (str): The label shown for the kind.
        pattern (str): The regular expression that matches an area of this kind.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    KIND_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9-]*$"

    kind: str = Field(description="The name of the kind, in kebab-case.")
    label: str = Field(description="The label shown for the kind.")
    pattern: str = Field(description="The regular expression that matches an area of this kind.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> str:
        """Check that ``kind`` is a kebab-case name and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped kind.

        Raises:
            SEAreaKindInvalidKind: If the value does not match ``KIND_PATTERN``.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.KIND_PATTERN, text):
            raise SEAreaKindInvalidKind(
                f"Invalid kind: {value!r}.",  # noqa: E501
                "Must be a kebab-case name.",
            )
        return text

    @field_validator("label", mode="before")
    def validate_label(cls, value: JsonValue) -> str:
        """Check that ``label`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped label.

        Raises:
            SEAreaKindInvalidLabel: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEAreaKindInvalidLabel(
                f"Invalid label: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return text

    @field_validator("pattern", mode="before")
    def validate_pattern(cls, value: JsonValue) -> str:
        """Check that ``pattern`` is a non-empty regular expression.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The pattern, as written.

        Raises:
            SEAreaKindInvalidPattern: If the value is no string, is empty or does not compile.
        """
        if not isinstance(value, str) or not value:
            raise SEAreaKindInvalidPattern(
                f"Invalid pattern: {value!r}.",  # noqa: E501
                "Must be a non-empty regular expression.",
            )
        try:
            re.compile(value)
        except re.error as error:
            raise SEAreaKindInvalidPattern(
                f"Invalid pattern: {value!r}.",  # noqa: E501
                "Must be a regular expression that compiles.",
            ) from error
        return value
