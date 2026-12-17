from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCreditWaitException(SEInvalidModelException):
    """Base class of every exception raised while validating a credit wait."""


class SECreditWaitInvalidProvider(SEInvalidCreditWaitException):
    """Exception raised when an invalid ``provider`` is provided."""


class SECreditWaitInvalidReason(SEInvalidCreditWaitException):
    """Exception raised when an invalid ``reason`` is provided."""


class SECreditWaitInvalidTask(SEInvalidCreditWaitException):
    """Exception raised when an invalid ``task`` is provided."""


class SECreditWaitInvalidUntil(SEInvalidCreditWaitException):
    """Exception raised when an invalid ``until`` is provided."""


class SECreditWaitRateLimitedWithoutUntil(SEInvalidCreditWaitException):
    """Exception raised when a rate-limited wait has no ``until``."""
