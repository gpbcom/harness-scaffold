from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPendingMoveException(SEInvalidModelException):
    """Exception raised when an invalid PendingMove is provided."""


class SEPendingMoveInvalidRoadmapId(SEInvalidPendingMoveException):
    """Exception raised when an invalid ``roadmap_id`` is provided."""


class SEPendingMoveInvalidState(SEInvalidPendingMoveException):
    """Exception raised when an invalid ``state`` is provided."""
