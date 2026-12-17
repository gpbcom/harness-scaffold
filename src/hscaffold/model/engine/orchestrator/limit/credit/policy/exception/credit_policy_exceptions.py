from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCreditPolicyException(SEInvalidModelException):
    """Exception raised when an invalid CreditPolicy is provided."""


class SECreditPolicyInvalidBackoffStep(SEInvalidCreditPolicyException):
    """Exception raised when an invalid back-off ``step`` is provided."""


class SECreditPolicyInvalidBudgets(SEInvalidCreditPolicyException):
    """Exception raised when invalid ``budgets`` are provided."""
