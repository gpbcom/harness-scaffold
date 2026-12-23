from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCacheEntryException(SEInvalidModelException):
    """Exception raised when an invalid CacheEntry is provided."""


class SECacheEntryInvalidClosed(SEInvalidCacheEntryException):
    """Exception raised when an invalid ``closed`` is provided."""


class SECacheEntryInvalidColumn(SEInvalidCacheEntryException):
    """Exception raised when an invalid ``column`` is provided."""


class SECacheEntryInvalidRoadmapId(SEInvalidCacheEntryException):
    """Exception raised when an invalid ``roadmap_id`` is provided."""
