from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTextEntryException(SEInvalidModelException):
    """Exception raised when an invalid TextEntry is provided."""


class SETextEntryInvalidKey(SEInvalidTextEntryException):
    """Exception raised when an invalid ``key`` is provided."""


class SETextEntryInvalidValue(SEInvalidTextEntryException):
    """Exception raised when an invalid ``value`` is provided."""
