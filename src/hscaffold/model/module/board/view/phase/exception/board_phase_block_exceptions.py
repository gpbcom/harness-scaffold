from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBoardPhaseBlockException(SEInvalidModelException):
    """Exception raised when an invalid BoardPhaseBlock is provided."""


class SEBoardPhaseBlockDuplicateTicket(SEInvalidBoardPhaseBlockException):
    """Exception raised when two lines of a phase share a ``roadmap_id``."""


class SEBoardPhaseBlockInvalidRoadmapId(SEInvalidBoardPhaseBlockException):
    """Exception raised when an invalid ``roadmap_id`` is provided."""


class SEBoardPhaseBlockInvalidTickets(SEInvalidBoardPhaseBlockException):
    """Exception raised when an invalid ``tickets`` is provided."""


class SEBoardPhaseBlockInvalidTitle(SEInvalidBoardPhaseBlockException):
    """Exception raised when an invalid ``title`` is provided."""
