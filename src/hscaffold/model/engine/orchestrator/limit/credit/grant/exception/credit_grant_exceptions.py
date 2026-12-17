from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCreditGrantException(SEInvalidModelException):
    """Base class of every exception raised while validating a credit grant."""


class SECreditGrantInvalidProvider(SEInvalidCreditGrantException):
    """Exception raised when an invalid ``provider`` is provided."""


class SECreditGrantInvalidShare(SEInvalidCreditGrantException):
    """Exception raised when an invalid ``share`` is provided."""


class SECreditGrantInvalidShareId(SEInvalidCreditGrantException):
    """Exception raised when an invalid ``share_id`` is provided."""


class SECreditGrantInvalidTakenAt(SEInvalidCreditGrantException):
    """Exception raised when an invalid ``taken_at`` is provided."""


class SECreditGrantInvalidTask(SEInvalidCreditGrantException):
    """Exception raised when an invalid ``task`` is provided."""
