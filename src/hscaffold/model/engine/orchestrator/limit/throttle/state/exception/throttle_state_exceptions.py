from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidThrottleStateException(SEInvalidModelException):
    """Base class of every exception raised while validating a throttle state."""


class SEThrottleStateInvalidHoldMetBy(SEInvalidThrottleStateException):
    """Exception raised when an invalid ``hold_met_by`` is provided."""


class SEThrottleStateInvalidHoldUntil(SEInvalidThrottleStateException):
    """Exception raised when an invalid ``hold_until`` is provided."""


class SEThrottleStateInvalidMaxRunning(SEInvalidThrottleStateException):
    """Exception raised when an invalid ``max_running`` is provided."""


class SEThrottleStateInvalidMaxStarts(SEInvalidThrottleStateException):
    """Exception raised when an invalid ``max_starts`` is provided."""


class SEThrottleStateInvalidRunning(SEInvalidThrottleStateException):
    """Exception raised when an invalid ``running`` is provided."""


class SEThrottleStateInvalidStarts(SEInvalidThrottleStateException):
    """Exception raised when an invalid ``starts`` is provided."""


class SEThrottleStateInvalidWaits(SEInvalidThrottleStateException):
    """Exception raised when an invalid ``waits`` is provided."""


class SEThrottleStateInvalidWarnings(SEInvalidThrottleStateException):
    """Exception raised when an invalid ``warnings`` is provided."""


class SEThrottleStateInvalidWindow(SEInvalidThrottleStateException):
    """Exception raised when an invalid ``window_s`` is provided."""
