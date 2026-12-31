from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBoardWatchCatalogException(SEInvalidModelException):
    """Exception raised when an invalid BoardWatchCatalog is provided."""


class SEBoardWatchCatalogInvalidOwnMarker(SEInvalidBoardWatchCatalogException):
    """Exception raised when an invalid ``own_marker`` is provided."""


class SEBoardWatchCatalogInvalidProtectedNames(SEInvalidBoardWatchCatalogException):
    """Exception raised when an invalid ``protected_names`` is provided."""


class SEBoardWatchCatalogInvalidProtectedPaths(SEInvalidBoardWatchCatalogException):
    """Exception raised when an invalid ``protected_paths`` is provided."""


class SEBoardWatchCatalogInvalidReasons(SEInvalidBoardWatchCatalogException):
    """Exception raised when an invalid ``reasons`` is provided."""


class SEBoardWatchCatalogInvalidReservedWords(SEInvalidBoardWatchCatalogException):
    """Exception raised when an invalid ``reserved_words`` is provided."""


class SEBoardWatchCatalogMissingReason(SEInvalidBoardWatchCatalogException):
    """Exception raised when a reason of the watch has no sentence."""
