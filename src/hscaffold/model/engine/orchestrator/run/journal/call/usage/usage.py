from __future__ import annotations

# Standard library imports
from sys import float_info
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.journal.call.usage.exception import (
    SECallUsageInvalidCost,
    SECallUsageInvalidTokens,
)


class CallUsage(BaseModel):
    """The tokens and the cost of one one-off call, over all its attempts.

    Attributes:
        NOT_KNOWN (ClassVar[str]): The word that stands for tokens that are not known.
        TOKENS_MIN (ClassVar[int]): The least number of tokens of one model.
        COST_MIN (ClassVar[float]): The least cost in US dollars.
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        tokens (Optional[Dict[str, int]]): The tokens per model summed over the attempts, ``None`` when not known.
        cost (Optional[float]): The cost in US dollars, ``None`` when not known.
    """

    NOT_KNOWN: ClassVar[str] = "not-known"
    TOKENS_MIN: ClassVar[int] = 0
    COST_MIN: ClassVar[float] = 0.0

    model_config = ConfigDict(extra="forbid", frozen=True)

    tokens: Optional[Dict[str, int]] = Field(
        default=None, description="The tokens per model summed over the attempts, None when not known."
    )
    cost: Optional[float] = Field(default=None, description="The cost in US dollars, None when not known.")

    @field_validator("tokens", mode="before")
    def validate_tokens(cls, value: JsonValue) -> Optional[Dict[str, int]]:
        """Check that ``tokens`` maps model names to counts, and strip the names.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Dict[str, int]]: The tokens per model, or ``None`` when not known.

        Raises:
            SECallUsageInvalidTokens: If the value is no mapping of distinct model names to counts.
        """
        if value is None or value == cls.NOT_KNOWN:
            return None
        entries = value if isinstance(value, dict) else {}
        tokens = {
            name.strip(): count
            for name, count in entries.items()
            if isinstance(name, str)
            and name.strip()
            and isinstance(count, int)
            and not isinstance(count, bool)
            and count >= cls.TOKENS_MIN
        }
        if not isinstance(value, dict) or len(tokens) != len(value):
            raise SECallUsageInvalidTokens(
                f"Invalid tokens: {value!r}.",
                f"Must map distinct model names to integers of at least {cls.TOKENS_MIN}.",
            )
        return tokens

    @field_validator("cost", mode="before")
    def validate_cost(cls, value: JsonValue) -> Optional[float]:
        """Check that ``cost`` is a finite number that is not negative.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[float]: The cost in US dollars, or ``None`` when not known.

        Raises:
            SECallUsageInvalidCost: If the value is no finite number of at least ``COST_MIN``.
        """
        if value is None:
            return None
        number = value if isinstance(value, (int, float)) and not isinstance(value, bool) else None
        if number is None or not cls.COST_MIN <= number <= float_info.max:
            raise SECallUsageInvalidCost(
                f"Invalid cost: {value!r}.", f"Must be a finite number of at least {cls.COST_MIN}."
            )
        return float(number)
