from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidStateEntryException(SEInvalidModelException):
    """Exception raised when an invalid StateEntry is provided."""


class SEStateEntryInvalidRoadmapId(SEInvalidStateEntryException):
    """Exception raised when an invalid ``roadmap_id`` is provided."""


class SEStateEntryInvalidState(SEInvalidStateEntryException):
    """Exception raised when an invalid ``state`` is provided."""
