from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCreditHoldException(SEInvalidModelException):
    """Base class of every exception raised while validating a credit hold."""


class SECreditHoldInvalidBackoffStep(SEInvalidCreditHoldException):
    """Exception raised when an invalid ``backoff_step`` is provided."""


class SECreditHoldInvalidMetBy(SEInvalidCreditHoldException):
    """Exception raised when an invalid ``met_by`` is provided."""


class SECreditHoldInvalidReportedAt(SEInvalidCreditHoldException):
    """Exception raised when an invalid ``reported_at`` is provided."""


class SECreditHoldInvalidUntil(SEInvalidCreditHoldException):
    """Exception raised when an invalid ``until`` is provided."""
