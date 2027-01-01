from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCountEntryException(SEInvalidModelException):
    """Exception raised when an invalid CountEntry is provided."""


class SECountEntryInvalidCount(SEInvalidCountEntryException):
    """Exception raised when an invalid ``count`` is provided."""


class SECountEntryInvalidKey(SEInvalidCountEntryException):
    """Exception raised when an invalid ``key`` is provided."""
