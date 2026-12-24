from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearPageInfoException(SEInvalidModelException):
    """Exception raised when an invalid LinearPageInfo is provided."""


class SELinearPageInfoInvalidEndCursor(SEInvalidLinearPageInfoException):
    """Exception raised when an invalid ``end_cursor`` is provided."""


class SELinearPageInfoInvalidHasNextPage(SEInvalidLinearPageInfoException):
    """Exception raised when an invalid ``has_next_page`` is provided."""
