from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.board.watch.answer.exception import (
    SEGateAnswerInvalidDecision,
    SEGateAnswerInvalidNumber,
)
from hscaffold.model.module.board.watch.enums import GateDecision


class GateAnswer(BaseModel):
    """The answer of the person at one gate of a pull request's fix round (UC-F6-09).

    Attributes:
        NUMBER_MIN (ClassVar[int]): The lowest pull request number.
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads aliases and field names.
        number (int): The pull request number.
        decision (GateDecision): What the person decided.
    """

    NUMBER_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    number: int = Field(description="The pull request number.")
    decision: GateDecision = Field(description="What the person decided.")

    @field_validator("number", mode="before")
    def validate_number(cls, value: JsonValue) -> int:
        """Check that ``number`` is an integer of at least ``NUMBER_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SEGateAnswerInvalidNumber: If the value is refused.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.NUMBER_MIN:
            raise SEGateAnswerInvalidNumber(
                f"Invalid number: {value!r}.", f"Must be an integer of at least {cls.NUMBER_MIN}."
            )
        return value

    @field_validator("decision", mode="before")
    def validate_decision(cls, value: JsonValue) -> GateDecision:
        """Check that ``decision`` is a ``GateDecision`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            GateDecision: The member.

        Raises:
            SEGateAnswerInvalidDecision: If the value is refused.
        """
        allowed = [member.value for member in GateDecision]
        if isinstance(value, str) and value in allowed:
            return GateDecision(value)
        raise SEGateAnswerInvalidDecision(f"Invalid decision: {value!r}.", f"Must be one of {', '.join(allowed)}.")
