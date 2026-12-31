from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.contradiction.judgement.exception import (
    SEContradictionJudgementInvalidContradiction,
    SEContradictionJudgementInvalidReason,
)


class ContradictionJudgement(BaseModel):
    """The answer of the agent that judges whether two statements contradict each other (BR-F4-08).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        contradiction (bool): Whether the two statements contradict each other.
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

    contradiction: bool = Field(description="Whether the two statements contradict each other.")
    reason: Optional[str] = Field(default=None, description="Why the agent judged so, or None.")

    @field_validator("contradiction", mode="before")
    def validate_contradiction(cls, value: JsonValue) -> bool:
        """Check that ``contradiction`` is a real bool.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEContradictionJudgementInvalidContradiction: If the value is no bool.
        """
        if not isinstance(value, bool):
            raise SEContradictionJudgementInvalidContradiction(
                f"Invalid contradiction: {value!r}.",  # noqa: E501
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
            SEContradictionJudgementInvalidReason: If the value is neither a string nor ``None``.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SEContradictionJudgementInvalidReason(
                f"Invalid reason: {value!r}.",  # noqa: E501
                "Must be a string.",
            )
        return value.strip() or None
