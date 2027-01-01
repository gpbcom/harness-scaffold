from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidListEntryException(SEInvalidModelException):
    """Exception raised when an invalid ListEntry is provided."""


class SEListEntryInvalidKey(SEInvalidListEntryException):
    """Exception raised when an invalid ``key`` is provided."""


class SEListEntryInvalidValues(SEInvalidListEntryException):
    """Exception raised when an invalid ``values`` is provided."""
