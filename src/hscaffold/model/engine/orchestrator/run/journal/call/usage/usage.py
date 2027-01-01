from __future__ import annotations

# Standard library imports
from sys import float_info
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.count.exception import SEInvalidCountEntryException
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
        tokens (Optional[List[CountEntry]]): The tokens per model summed over the attempts, ``None`` when not known.
        cost (Optional[float]): The cost in US dollars, ``None`` when not known.
    """

    NOT_KNOWN: ClassVar[str] = "not-known"
    TOKENS_MIN: ClassVar[int] = 0
    COST_MIN: ClassVar[float] = 0.0

    model_config = ConfigDict(extra="forbid", frozen=True)

    tokens: Optional[List[CountEntry]] = Field(
        default=None, description="The tokens per model summed over the attempts, None when not known."
    )
    cost: Optional[float] = Field(default=None, description="The cost in US dollars, None when not known.")

    @field_validator("tokens", mode="before")
    def validate_tokens(cls, value: Optional[Union[JsonValue, List[CountEntry]]]) -> Optional[List[CountEntry]]:
        """Check that ``tokens`` gives one count per model name, and strip the names.

        Args:
            value (Optional[Union[JsonValue, List[CountEntry]]]): A mapping of model names to counts, or a list of
                entries or of their mappings.

        Returns:
            Optional[List[CountEntry]]: One entry per model name in the order given, or ``None`` when not known.

        Raises:
            SECallUsageInvalidTokens: If the value is neither shape, or gives a blank or repeated name, or a count
                that is not an integer of at least ``TOKENS_MIN``.
        """
        if value is None or value == cls.NOT_KNOWN:
            return None
        message = (
            f"Invalid tokens: {value!r}.",
            f"Must map distinct model names to integers of at least {cls.TOKENS_MIN}.",
        )
        if not isinstance(value, (dict, list)):
            raise SECallUsageInvalidTokens(*message)
        items = (
            [{"key": name, "count": count} for name, count in value.items()] if isinstance(value, dict) else list(value)
        )
        try:
            entries = [CountEntry.model_validate(item) for item in items]
            tokens = [CountEntry(key=entry.key.strip(), count=entry.count) for entry in entries]
        except (SEInvalidCountEntryException, ValidationError) as error:
            raise SECallUsageInvalidTokens(*message) from error
        if len({entry.key for entry in tokens}) != len(tokens):
            raise SECallUsageInvalidTokens(*message)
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

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_serializer("tokens")
    def serialize_tokens(self, value: Optional[List[CountEntry]]) -> Optional[Dict[str, int]]:
        """Write the tokens as the mapping of model names to counts.

        Args:
            value (Optional[List[CountEntry]]): The entries.

        Returns:
            Optional[Dict[str, int]]: The tokens per model, in the order of the entries, or ``None`` when not known.
        """
        return None if value is None else {entry.key: entry.count for entry in value}
