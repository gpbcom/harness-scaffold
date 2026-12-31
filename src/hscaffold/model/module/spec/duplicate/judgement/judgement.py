from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.duplicate.judgement.exception import (
    SEDuplicateJudgementInvalidReason,
    SEDuplicateJudgementInvalidSame,
)


class DuplicateJudgement(BaseModel):
    """The answer of the agent that judges whether two pages describe one persona or entity (BR-F4-14).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        same (bool): Whether the two pages describe the same persona or entity.
        reason (Optional[str]): Why the agent judged so, or ``None``.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    same: bool = Field(description="Whether the two pages describe the same persona or entity.")
    reason: Optional[str] = Field(default=None, description="Why the agent judged so, or None.")

    @field_validator("same", mode="before")
    def validate_same(cls, value: JsonValue) -> bool:
        """Check that ``same`` is a real bool.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEDuplicateJudgementInvalidSame: If the value is no bool.
        """
        if not isinstance(value, bool):
            raise SEDuplicateJudgementInvalidSame(
                f"Invalid same: {value!r}.",  # noqa: E501
                "Must be true or false.",
            )
        return value

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> Optional[str]:
        """Check that ``reason`` is a string or ``None``, strip it, and turn an empty one into ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped reason, or ``None``.

        Raises:
            SEDuplicateJudgementInvalidReason: If the value is neither a string nor ``None``.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SEDuplicateJudgementInvalidReason(
                f"Invalid reason: {value!r}.",  # noqa: E501
                "Must be a string.",
            )
        return value.strip() or None
