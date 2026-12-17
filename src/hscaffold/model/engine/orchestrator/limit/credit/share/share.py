from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.limit.credit.share.exception import (
    SECreditShareInvalidRequestsPerMinute,
    SECreditShareInvalidTokensPerMinute,
)


class CreditShare(BaseModel):
    """The share of a provider's budget that one agent holds while it runs.

    Attributes:
        REQUESTS_PER_MINUTE_MIN (int): The least requests per minute.
        TOKENS_PER_MINUTE_MIN (int): The least tokens per minute.
        requests_per_minute (int): The requests per minute the agent may spend.
        tokens_per_minute (int): The tokens per minute the agent may spend.
    """

    REQUESTS_PER_MINUTE_MIN: ClassVar[int] = 0
    TOKENS_PER_MINUTE_MIN: ClassVar[int] = 0

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    requests_per_minute: int = Field(default=None, description="The requests per minute the agent may spend.")  # type: ignore[assignment]
    tokens_per_minute: int = Field(default=None, description="The tokens per minute the agent may spend.")  # type: ignore[assignment]

    @field_validator("requests_per_minute", mode="before")
    def validate_requests_per_minute(cls, value: JsonValue) -> int:
        """Check that the count is an integer of at least its minimum.

        Args:
            value (JsonValue): The raw count.

        Returns:
            int: The count.

        Raises:
            SECreditShareInvalidRequestsPerMinute: If the value is not an integer of at least the minimum.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.REQUESTS_PER_MINUTE_MIN:
            raise SECreditShareInvalidRequestsPerMinute(
                f"Invalid requests_per_minute: {value!r}.",
                f"Must be an integer of at least {cls.REQUESTS_PER_MINUTE_MIN}.",
            )
        return value

    @field_validator("tokens_per_minute", mode="before")
    def validate_tokens_per_minute(cls, value: JsonValue) -> int:
        """Check that the count is an integer of at least its minimum.

        Args:
            value (JsonValue): The raw count.

        Returns:
            int: The count.

        Raises:
            SECreditShareInvalidTokensPerMinute: If the value is not an integer of at least the minimum.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.TOKENS_PER_MINUTE_MIN:
            raise SECreditShareInvalidTokensPerMinute(
                f"Invalid tokens_per_minute: {value!r}.",
                f"Must be an integer of at least {cls.TOKENS_PER_MINUTE_MIN}.",
            )
        return value
