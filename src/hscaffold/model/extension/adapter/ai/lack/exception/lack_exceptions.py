from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLackException(SEInvalidModelException):
    """Exception raised when an invalid Lack is provided."""


class SELackInvalidCapability(SEInvalidLackException):
    """Exception raised when an invalid ``capability`` is provided."""


class SELackInvalidMessage(SEInvalidLackException):
    """Exception raised when an invalid ``message`` is provided."""


class SELackInvalidReplacement(SEInvalidLackException):
    """Exception raised when an invalid ``replacement`` is provided."""
