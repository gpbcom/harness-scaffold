from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCountGroupException(SEInvalidModelException):
    """Exception raised when an invalid CountGroup is provided."""


class SECountGroupInvalidCounts(SEInvalidCountGroupException):
    """Exception raised when an invalid ``counts`` is provided."""


class SECountGroupInvalidKey(SEInvalidCountGroupException):
    """Exception raised when an invalid ``key`` is provided."""
