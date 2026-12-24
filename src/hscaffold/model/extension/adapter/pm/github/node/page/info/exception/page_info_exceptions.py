from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPageInfoException(SEInvalidModelException):
    """Exception raised when an invalid PageInfo is provided."""


class SEPageInfoInvalidEndCursor(SEInvalidPageInfoException):
    """Exception raised when an invalid ``end_cursor`` is provided."""


class SEPageInfoInvalidHasNextPage(SEInvalidPageInfoException):
    """Exception raised when an invalid ``has_next_page`` is provided."""
