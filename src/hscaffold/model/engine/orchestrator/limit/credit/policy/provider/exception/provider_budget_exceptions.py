from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProviderBudgetException(SEInvalidModelException):
    """Exception raised when an invalid ProviderBudget is provided."""


class SEProviderBudgetInvalidBudget(SEInvalidProviderBudgetException):
    """Exception raised when an invalid ``budget`` is provided."""


class SEProviderBudgetInvalidProvider(SEInvalidProviderBudgetException):
    """Exception raised when an invalid ``provider`` is provided."""
