from __future__ import annotations

# Standard library imports
from sys import float_info
from typing import ClassVar, Dict, Optional, Type

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.module.rule.efficiency.variant.exception import (
    SEInvalidVariantGroupException,
    SEVariantGroupInvalidContext,
    SEVariantGroupInvalidCost,
    SEVariantGroupInvalidFindings,
    SEVariantGroupInvalidKind,
    SEVariantGroupInvalidRework,
    SEVariantGroupInvalidSteps,
    SEVariantGroupInvalidTimeS,
    SEVariantGroupInvalidTokens,
    SEVariantGroupInvalidValue,
)


class VariantGroup(BaseModel):
    """The figures of the steps that ran with one value of a shaping input, the other inputs being the same.

    Attributes:
        STEPS_MIN (ClassVar[int]): The fewest steps of a group.
        COUNT_EXCEPTIONS (ClassVar[Dict[str, Type[SEInvalidVariantGroupException]]]): The exception of each count.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        kind (ShapingInputKind): The kind of the shaping input compared.
        value (str): The value of the input in this group.
        context (str): The other inputs shared by the compared groups.
        steps (int): The number of steps of the group.
        time_s (Optional[int]): The elapsed seconds, None when not known.
        tokens (Optional[int]): The tokens used, None when not known.
        cost (Optional[float]): The cost, None when not known.
        rework (Optional[int]): The rework, None when not known.
        findings (Optional[int]): The review findings, None when not known.
    """

    STEPS_MIN: ClassVar[int] = 1
    COUNT_EXCEPTIONS: ClassVar[Dict[str, Type[SEInvalidVariantGroupException]]] = {
        "time_s": SEVariantGroupInvalidTimeS,
        "tokens": SEVariantGroupInvalidTokens,
        "rework": SEVariantGroupInvalidRework,
        "findings": SEVariantGroupInvalidFindings,
    }

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    kind: ShapingInputKind = Field(description="The kind of the shaping input compared.")
    value: str = Field(description="The value of the input in this group.")
    context: str = Field(description="The other inputs shared by the compared groups.")
    steps: int = Field(description="The number of steps of the group.")
    time_s: Optional[int] = Field(default=None, description="The elapsed seconds, None when not known.")
    tokens: Optional[int] = Field(default=None, description="The tokens used, None when not known.")
    cost: Optional[float] = Field(default=None, description="The cost, None when not known.")
    rework: Optional[int] = Field(default=None, description="The rework, None when not known.")
    findings: Optional[int] = Field(default=None, description="The review findings, None when not known.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ShapingInputKind:
        """Check that ``kind`` is a kind of shaping input.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ShapingInputKind: The kind.

        Raises:
            SEVariantGroupInvalidKind: If the value names no kind.
        """
        kinds = [kind.value for kind in ShapingInputKind]
        if not isinstance(value, str) or value not in kinds:
            raise SEVariantGroupInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(kinds)}.")
        return ShapingInputKind(value)

    @field_validator("value", mode="before")
    def validate_value(cls, value: JsonValue) -> str:
        """Check that ``value`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEVariantGroupInvalidValue: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEVariantGroupInvalidValue(f"Invalid value: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("context", mode="before")
    def validate_context(cls, value: JsonValue) -> str:
        """Check that ``context`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEVariantGroupInvalidContext: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEVariantGroupInvalidContext(f"Invalid context: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("steps", mode="before")
    def validate_steps(cls, value: JsonValue) -> int:
        """Check that ``steps`` is an integer of at least one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number of steps.

        Raises:
            SEVariantGroupInvalidSteps: If the value is no integer of at least ``STEPS_MIN``.
        """
        if not isinstance(value, int) or isinstance(value, bool) or value < cls.STEPS_MIN:
            raise SEVariantGroupInvalidSteps(f"Invalid steps: {value!r}.", f"Must be an integer >= {cls.STEPS_MIN}.")
        return value

    @field_validator("time_s", "tokens", "rework", "findings", mode="before")
    def validate_counts(cls, value: JsonValue, info: ValidationInfo) -> Optional[int]:
        """Check that a count is None, when not known, or an integer of zero or more.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): Names the field being validated.

        Returns:
            Optional[int]: The count, or None when not known.

        Raises:
            SEInvalidVariantGroupException: The exception of the field, if the value is no integer of zero or more.
        """
        if value is None:
            return None
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            field = str(info.field_name)
            key = field.replace("_", "-")
            raise cls.COUNT_EXCEPTIONS[field](f"Invalid {key}: {value!r}.", "Must be an integer >= 0.")
        return value

    @field_validator("cost", mode="before")
    def validate_cost(cls, value: JsonValue) -> Optional[float]:
        """Check that ``cost`` is None, when not known, or a finite number of zero or more.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[float]: The cost, or None when not known.

        Raises:
            SEVariantGroupInvalidCost: If the value is no finite number of zero or more.
        """
        if value is None:
            return None
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= float_info.max:
            raise SEVariantGroupInvalidCost(f"Invalid cost: {value!r}.", "Must be a finite number >= 0.")
        return float(value)
