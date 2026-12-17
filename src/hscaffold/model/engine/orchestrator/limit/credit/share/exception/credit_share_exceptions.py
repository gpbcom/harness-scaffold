from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCreditShareException(SEInvalidModelException):
    """Base class of every exception raised while validating a credit share."""


class SECreditShareInvalidRequestsPerMinute(SEInvalidCreditShareException):
    """Exception raised when an invalid ``requests_per_minute`` is provided."""


class SECreditShareInvalidTokensPerMinute(SEInvalidCreditShareException):
    """Exception raised when an invalid ``tokens_per_minute`` is provided."""
