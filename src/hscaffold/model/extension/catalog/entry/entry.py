from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.catalog.entry.exception import (
    SEModelEntryInvalidContextTokens,
    SEModelEntryInvalidName,
    SEModelEntryInvalidPrice,
    SEModelEntryInvalidTurnLimit,
)


class ModelEntry(BaseModel):
    """One model of a provider's catalogue, with the figures that are known about it.

    Attributes:
        NOT_KNOWN (str): The word a catalogue writes for a figure that is not known.
        TURN_LIMIT_MIN (int): The smallest turn limit.
        CONTEXT_TOKENS_MIN (int): The smallest context size, in tokens.
        PRICE_MIN (float): The smallest price per token, in US dollars.
        name (str): The name of the model, as the provider calls it.
        turn_limit (Optional[int]): The most turns an agent may take, or ``None`` if not known.
        context_tokens (Optional[int]): The size of the context, in tokens, or ``None`` if not known.
        input_usd_per_token (Optional[float]): The price of an input token, in US dollars, or ``None``.
        output_usd_per_token (Optional[float]): The price of an output token, in US dollars, or ``None``.
    """

    NOT_KNOWN: ClassVar[str] = "not-known"
    TURN_LIMIT_MIN: ClassVar[int] = 1
    CONTEXT_TOKENS_MIN: ClassVar[int] = 1
    PRICE_MIN: ClassVar[float] = 0.0

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    name: str = Field(default=None, description="The name of the model, as the provider calls it.")  # type: ignore[assignment]
    turn_limit: Optional[int] = Field(default=None, description="The most turns an agent may take, if known.")
    context_tokens: Optional[int] = Field(default=None, description="The size of the context in tokens, if known.")
    input_usd_per_token: Optional[float] = Field(default=None, description="The price of an input token in USD.")
    output_usd_per_token: Optional[float] = Field(default=None, description="The price of an output token in USD.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEModelEntryInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEModelEntryInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("turn_limit", mode="before")
    def validate_turn_limit(cls, value: JsonValue) -> Optional[int]:
        """Check that the turn limit is a whole number of at least the minimum, or not known.

        Args:
            value (JsonValue): The raw turn limit.

        Returns:
            Optional[int]: The turn limit, or ``None`` if not known.

        Raises:
            SEModelEntryInvalidTurnLimit: If the value is neither not known nor a valid number.
        """
        if value is None or value == cls.NOT_KNOWN:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.TURN_LIMIT_MIN:
            raise SEModelEntryInvalidTurnLimit(
                f"Invalid turn_limit: {value!r}.",
                f"Must be a whole number of at least {cls.TURN_LIMIT_MIN}, or {cls.NOT_KNOWN}.",
            )
        return value

    @field_validator("context_tokens", mode="before")
    def validate_context_tokens(cls, value: JsonValue) -> Optional[int]:
        """Check that the context size is a whole number of at least the minimum, or not known.

        Args:
            value (JsonValue): The raw context size.

        Returns:
            Optional[int]: The context size, or ``None`` if not known.

        Raises:
            SEModelEntryInvalidContextTokens: If the value is neither not known nor a valid number.
        """
        if value is None or value == cls.NOT_KNOWN:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.CONTEXT_TOKENS_MIN:
            raise SEModelEntryInvalidContextTokens(
                f"Invalid context_tokens: {value!r}.",
                f"Must be a whole number of at least {cls.CONTEXT_TOKENS_MIN}, or {cls.NOT_KNOWN}.",
            )
        return value

    @field_validator("input_usd_per_token", "output_usd_per_token", mode="before")
    def validate_price(cls, value: JsonValue) -> Optional[float]:
        """Check that a price is a number of at least the minimum, or not known.

        Args:
            value (JsonValue): The raw price.

        Returns:
            Optional[float]: The price as a float, or ``None`` if not known.

        Raises:
            SEModelEntryInvalidPrice: If the value is neither not known nor a valid number.
        """
        if value is None or value == cls.NOT_KNOWN:
            return None
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < cls.PRICE_MIN:
            raise SEModelEntryInvalidPrice(
                f"Invalid price: {value!r}.",
                f"Must be a number of at least {cls.PRICE_MIN}, or {cls.NOT_KNOWN}.",
            )
        return float(value)
