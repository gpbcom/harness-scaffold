from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional, Tuple

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.contradiction.enums import ContradictionValueKind
from hscaffold.model.module.spec.contradiction.value.exception import (
    SEStatementValueInvalidKind,
    SEStatementValueInvalidSpan,
    SEStatementValueInvalidUnit,
    SEStatementValueInvalidValue,
)


class StatementValue(BaseModel):
    """One value found in a statement, such as a number with its unit.

    Attributes:
        KEBAB_PATTERN (ClassVar[str]): The pattern of a kebab-case key.
        kind (ContradictionValueKind): The kind of the value.
        unit (Optional[str]): The canonical key of its unit, if any.
        value (str): The value, on one line.
        span (str): The text the value was read from, kept as found in the line.
    """

    KEBAB_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: ContradictionValueKind = Field(description="The kind of the value.")
    unit: Optional[str] = Field(default=None, description="The canonical key of its unit, if any.")
    value: str = Field(description="The value, on one line.")
    span: str = Field(description="The text the value was read from, kept as found in the line.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def key(self) -> Tuple[str, str]:
        """The key two values share when they are about the same thing.

        Returns:
            Tuple[str, str]: The value of the kind and the unit, empty when there is none.
        """
        return (self.kind.value, self.unit or "")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ContradictionValueKind:
        """Check that ``kind`` is a value kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ContradictionValueKind: The kind.

        Raises:
            SEStatementValueInvalidKind: If the value is no kind.
        """
        if isinstance(value, ContradictionValueKind):
            return value
        allowed = [kind.value for kind in ContradictionValueKind]
        if isinstance(value, str) and value.strip() in allowed:
            return ContradictionValueKind(value.strip())
        raise SEStatementValueInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("unit", mode="before")
    def validate_unit(cls, value: JsonValue) -> Optional[str]:
        """Check that ``unit`` is ``None`` or a kebab-case key and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped unit, or ``None``.

        Raises:
            SEStatementValueInvalidUnit: If the value is no kebab-case key.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.KEBAB_PATTERN, text):
            raise SEStatementValueInvalidUnit(
                f"Invalid unit: {value!r}.",
                "Must be a kebab-case key of lower-case letters, digits and single hyphens.",
            )
        return text

    @field_validator("value", mode="before")
    def validate_value(cls, value: JsonValue) -> str:
        """Check that ``value`` is a non-empty one-line string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped value.

        Raises:
            SEStatementValueInvalidValue: If the value is no string, is empty or holds a line break.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or "\r" in text or "\n" in text:
            raise SEStatementValueInvalidValue(f"Invalid value: {value!r}.", "Must be a non-empty single line.")
        return text

    @field_validator("span", mode="before")
    def validate_span(cls, value: JsonValue) -> str:
        """Check that ``span`` is a non-empty one-line string and keep it as found.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The span, not stripped.

        Raises:
            SEStatementValueInvalidSpan: If the value is no string, is empty or holds a line break.
        """
        if not isinstance(value, str) or not value or "\r" in value or "\n" in value:
            raise SEStatementValueInvalidSpan(f"Invalid span: {value!r}.", "Must be a non-empty single line.")
        return value
