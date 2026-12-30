from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidThrottleWaitException(SEInvalidModelException):
    """Base class of every exception raised while validating a throttle wait."""


class SEThrottleWaitInvalidReason(SEInvalidThrottleWaitException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEThrottleWaitInvalidSince(SEInvalidThrottleWaitException):
    """Exception raised when an invalid ``since`` is provided."""


class SEThrottleWaitInvalidTask(SEInvalidThrottleWaitException):
    """Exception raised when an invalid ``task`` is provided."""


class SEThrottleWaitInvalidUntil(SEInvalidThrottleWaitException):
    """Exception raised when an invalid ``until`` is provided."""
