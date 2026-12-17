from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDegradationException(SEInvalidModelException):
    """Exception raised when an invalid Degradation is provided."""


class SEDegradationInvalidAdapter(SEInvalidDegradationException):
    """Exception raised when an invalid ``adapter`` is provided."""


class SEDegradationInvalidInstead(SEInvalidDegradationException):
    """Exception raised when an invalid ``instead`` is provided."""


class SEDegradationInvalidOperation(SEInvalidDegradationException):
    """Exception raised when an invalid ``operation`` is provided."""


class SEDegradationInvalidReason(SEInvalidDegradationException):
    """Exception raised when an invalid ``reason`` is provided."""
