from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBoardCacheException(SEInvalidModelException):
    """Exception raised when an invalid BoardCache is provided."""


class SEBoardCacheDuplicateEntry(SEInvalidBoardCacheException):
    """Exception raised when two entries share a roadmap id."""


class SEBoardCacheDuplicatePending(SEInvalidBoardCacheException):
    """Exception raised when two pending moves share a roadmap id."""


class SEBoardCacheInvalidEntries(SEInvalidBoardCacheException):
    """Exception raised when an invalid ``entries`` is provided."""


class SEBoardCacheInvalidPending(SEInvalidBoardCacheException):
    """Exception raised when an invalid ``pending`` is provided."""
