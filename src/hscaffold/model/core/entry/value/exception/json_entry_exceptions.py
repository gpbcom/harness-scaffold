from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidJsonEntryException(SEInvalidModelException):
    """Exception raised when an invalid JsonEntry is provided."""


class SEJsonEntryInvalidKey(SEInvalidJsonEntryException):
    """Exception raised when an invalid ``key`` is provided."""
