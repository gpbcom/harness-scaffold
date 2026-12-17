from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.engine.orchestrator.limit.credit.budget.exception import (
    SECreditBudgetInvalidRequestsPerMinute,
    SECreditBudgetInvalidTokensPerMinute,
)


class CreditBudget(HarnessSection):
    """One provider's entry of ``orchestrator.credit``: its budget shared by every session of the machine.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section.
        REQUESTS_PER_MINUTE_MIN (ClassVar[int]): The smallest requests per minute.
        TOKENS_PER_MINUTE_MIN (ClassVar[int]): The smallest tokens per minute.
        requests_per_minute (Optional[int]): The requests per minute every session together may use, or ``None``
            for no limit on requests.
        tokens_per_minute (Optional[int]): The tokens per minute every session together may use, or ``None`` for
            no limit on tokens.
    """

    SECTION: ClassVar[str] = "orchestrator.credit"
    REQUESTS_PER_MINUTE_MIN: ClassVar[int] = 1
    TOKENS_PER_MINUTE_MIN: ClassVar[int] = 1

    requests_per_minute: Optional[int] = Field(
        default=None, description="The requests per minute every session together may use, or None for no limit."
    )
    tokens_per_minute: Optional[int] = Field(
        default=None, description="The tokens per minute every session together may use, or None for no limit."
    )

    @field_validator("requests_per_minute", mode="before")
    def validate_requests_per_minute(cls, value: JsonValue) -> Optional[int]:
        """Check the requests per minute.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Optional[int]: The value, or ``None`` for no limit.

        Raises:
            SECreditBudgetInvalidRequestsPerMinute: If it is not an integer in range.
        """
        if value is None:
            return None
        if isinstance(value, int) and not isinstance(value, bool) and value >= CreditBudget.REQUESTS_PER_MINUTE_MIN:
            return value
        raise SECreditBudgetInvalidRequestsPerMinute(
            f"Invalid requests-per-minute: {value!r}.",
            f"Must be an integer of at least {CreditBudget.REQUESTS_PER_MINUTE_MIN}.",
        )

    @field_validator("tokens_per_minute", mode="before")
    def validate_tokens_per_minute(cls, value: JsonValue) -> Optional[int]:
        """Check the tokens per minute.

        Args:
            value (JsonValue): The raw value.

        Returns:
            Optional[int]: The value, or ``None`` for no limit.

        Raises:
            SECreditBudgetInvalidTokensPerMinute: If it is not an integer in range.
        """
        if value is None:
            return None
        if isinstance(value, int) and not isinstance(value, bool) and value >= CreditBudget.TOKENS_PER_MINUTE_MIN:
            return value
        raise SECreditBudgetInvalidTokensPerMinute(
            f"Invalid tokens-per-minute: {value!r}.",
            f"Must be an integer of at least {CreditBudget.TOKENS_PER_MINUTE_MIN}.",
        )
