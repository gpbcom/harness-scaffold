from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDocumentIconCatalogException(SEInvalidModelException):
    """Exception raised when an invalid DocumentIconCatalog is provided."""


class SEDocumentIconCatalogDuplicateIcon(SEInvalidDocumentIconCatalogException):
    """Exception raised when two entries of the catalogue share one icon."""


class SEDocumentIconCatalogDuplicateName(SEInvalidDocumentIconCatalogException):
    """Exception raised when two entries of the catalogue share one name."""


class SEDocumentIconCatalogInvalidIcons(SEInvalidDocumentIconCatalogException):
    """Exception raised when an invalid ``icons`` is provided."""
