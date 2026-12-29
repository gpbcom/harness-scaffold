from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMcpCatalogException(SEInvalidModelException):
    """Exception raised when an invalid McpCatalog is provided."""


class SEMcpCatalogDuplicateTool(SEInvalidMcpCatalogException):
    """Exception raised when two tools of the catalogue share one name."""


class SEMcpCatalogInvalidTools(SEInvalidMcpCatalogException):
    """Exception raised when an invalid ``tools`` is provided."""
