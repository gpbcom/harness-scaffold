from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidNodePageException(SEInvalidModelException):
    """Exception raised when an invalid NodePage is provided."""


class SENodePageInvalidNodes(SEInvalidNodePageException):
    """Exception raised when an invalid ``nodes`` is provided."""


class SENodePageInvalidPageInfo(SEInvalidNodePageException):
    """Exception raised when an invalid ``page_info`` is provided."""
