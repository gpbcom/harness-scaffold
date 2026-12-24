from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecChangeTextException(SEInvalidModelException):
    """Exception raised when an invalid SpecChangeText is provided."""


class SESpecChangeTextInvalidPath(SEInvalidSpecChangeTextException):
    """Exception raised when an invalid ``path`` is provided."""


class SESpecChangeTextInvalidText(SEInvalidSpecChangeTextException):
    """Exception raised when an invalid ``text`` is provided."""
