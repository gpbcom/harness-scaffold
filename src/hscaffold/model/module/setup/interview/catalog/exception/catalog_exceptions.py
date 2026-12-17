from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCatalogException(SEInvalidModelException):
    """Exception raised when an invalid catalogue is provided."""


class SECatalogDuplicateId(SEInvalidCatalogException):
    """Exception raised when two topics share one ``id``."""


class SECatalogDuplicateTitle(SEInvalidCatalogException):
    """Exception raised when two topics share one ``title``."""


class SECatalogInvalidTopics(SEInvalidCatalogException):
    """Exception raised when invalid ``topics`` are provided."""


class SECatalogInvalidVersion(SEInvalidCatalogException):
    """Exception raised when an invalid ``version`` is provided."""


class SECatalogLateAnswer(SEInvalidCatalogException):
    """Exception raised when a condition names an answer that is not asked before it."""
