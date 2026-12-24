from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackChangeException(SEInvalidModelException):
    """Exception raised when an invalid PackChange is provided."""


class SEPackChangeInvalidCurrent(SEInvalidPackChangeException):
    """Exception raised when an invalid ``current`` is provided."""


class SEPackChangeInvalidDifferences(SEInvalidPackChangeException):
    """Exception raised when an invalid ``differences`` is provided."""


class SEPackChangeInvalidPreview(SEInvalidPackChangeException):
    """Exception raised when an invalid ``preview`` is provided."""


class SEPackChangeMismatch(SEInvalidPackChangeException):
    """Exception raised when the offered pack is not the one the current pin holds."""
