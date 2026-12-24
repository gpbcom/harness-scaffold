from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidNotionDatabaseException(SEInvalidModelException):
    """Exception raised when an invalid NotionDatabase is provided."""


class SENotionDatabaseInvalidId(SEInvalidNotionDatabaseException):
    """Exception raised when an invalid ``id`` is provided."""


class SENotionDatabaseInvalidName(SEInvalidNotionDatabaseException):
    """Exception raised when an invalid ``name`` is provided."""


class SENotionDatabaseInvalidProperties(SEInvalidNotionDatabaseException):
    """Exception raised when an invalid ``properties`` is provided."""


class SENotionDatabaseInvalidUrl(SEInvalidNotionDatabaseException):
    """Exception raised when an invalid ``url`` is provided."""
