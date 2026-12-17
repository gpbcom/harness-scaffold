from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCreditBudgetException(SEInvalidModelException):
    """Exception raised when an invalid CreditBudget is provided."""


class SECreditBudgetInvalidRequestsPerMinute(SEInvalidCreditBudgetException):
    """Exception raised when an invalid ``requests-per-minute`` is provided."""


class SECreditBudgetInvalidTokensPerMinute(SEInvalidCreditBudgetException):
    """Exception raised when an invalid ``tokens-per-minute`` is provided."""
