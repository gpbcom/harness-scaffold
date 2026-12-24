from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidNotionPageException(SEInvalidModelException):
    """Exception raised when an invalid NotionPage is provided."""


class SENotionPageInvalidArchived(SEInvalidNotionPageException):
    """Exception raised when an invalid ``archived`` is provided."""


class SENotionPageInvalidId(SEInvalidNotionPageException):
    """Exception raised when an invalid ``id`` is provided."""


class SENotionPageInvalidProperties(SEInvalidNotionPageException):
    """Exception raised when an invalid ``properties`` is provided."""


class SENotionPageInvalidUrl(SEInvalidNotionPageException):
    """Exception raised when an invalid ``url`` is provided."""
