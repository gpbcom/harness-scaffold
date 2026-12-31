from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackBaseException(SEInvalidModelException):
    """Exception raised when an invalid PackBase is provided."""


class SEPackBaseInvalidName(SEInvalidPackBaseException):
    """Exception raised when an invalid ``name`` is provided."""


class SEPackBaseInvalidRange(SEInvalidPackBaseException):
    """Exception raised when an invalid ``range`` is provided."""


class SEPackBaseInvalidText(SEInvalidPackBaseException):
    """Exception raised when an invalid ``text`` is provided."""
