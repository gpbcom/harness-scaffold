from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CreditWaitReason(StrEnum):
    """Why an agent waits for credit.

    Attributes:
        RATE_LIMITED: The provider answered with a rate limit and is on hold.
        REQUESTS_SPENT: The requests per minute of the budget are spent.
        TOKENS_SPENT: The tokens per minute of the budget are spent.
    """

    RATE_LIMITED = "rate-limited"
    REQUESTS_SPENT = "requests-spent"
    TOKENS_SPENT = "tokens-spent"
