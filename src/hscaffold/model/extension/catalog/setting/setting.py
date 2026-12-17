from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.catalog.enums import ReasoningKind, ReasoningLevel
from hscaffold.model.extension.catalog.setting.exception import (
    SEReasoningSettingInvalidKind,
    SEReasoningSettingInvalidLevel,
    SEReasoningSettingInvalidValue,
)


class ReasoningSetting(BaseModel):
    """The provider's own setting for one reasoning level.

    Attributes:
        level (ReasoningLevel): The provider-neutral level the setting stands for.
        kind (ReasoningKind): The kind of setting the provider uses.
        value (str): The value to give the setting.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    level: ReasoningLevel = Field(default=None, description="The level the setting stands for.")  # type: ignore[assignment]
    kind: ReasoningKind = Field(default=None, description="The kind of setting the provider uses.")  # type: ignore[assignment]
    value: str = Field(default=None, description="The value to give the setting.")  # type: ignore[assignment]

    @field_validator("level", mode="before")
    def validate_level(cls, value: JsonValue) -> ReasoningLevel:
        """Check that the level is a reasoning level or its value.

        Args:
            value (JsonValue): The raw level.

        Returns:
            ReasoningLevel: The level.

        Raises:
            SEReasoningSettingInvalidLevel: If the value is not a reasoning level.
        """
        try:
            if isinstance(value, str):
                return ReasoningLevel(value)
        except ValueError as error:
            raise SEReasoningSettingInvalidLevel(
                f"Invalid level: {value!r}.",
                "Must be low, medium or high.",
            ) from error
        raise SEReasoningSettingInvalidLevel(
            f"Invalid level: {value!r}.",
            "Must be low, medium or high.",
        )

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ReasoningKind:
        """Check that the kind is a reasoning kind or its value.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            ReasoningKind: The kind.

        Raises:
            SEReasoningSettingInvalidKind: If the value is not a reasoning kind.
        """
        try:
            if isinstance(value, str):
                return ReasoningKind(value)
        except ValueError as error:
            raise SEReasoningSettingInvalidKind(
                f"Invalid kind: {value!r}.",
                "Must be effort, reasoning-effort or thinking-budget.",
            ) from error
        raise SEReasoningSettingInvalidKind(
            f"Invalid kind: {value!r}.",
            "Must be effort, reasoning-effort or thinking-budget.",
        )

    @field_validator("value", mode="before")
    def validate_value(cls, value: JsonValue) -> str:
        """Check that the value is a non-empty string.

        Args:
            value (JsonValue): The raw value.

        Returns:
            str: The stripped value.

        Raises:
            SEReasoningSettingInvalidValue: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEReasoningSettingInvalidValue(
                f"Invalid value: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
