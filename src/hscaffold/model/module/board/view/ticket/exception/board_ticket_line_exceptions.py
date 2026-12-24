from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBoardTicketLineException(SEInvalidModelException):
    """Exception raised when an invalid BoardTicketLine is provided."""


class SEBoardTicketLineInvalidAssignee(SEInvalidBoardTicketLineException):
    """Exception raised when an invalid ``assignee`` is provided."""


class SEBoardTicketLineInvalidBlockedBy(SEInvalidBoardTicketLineException):
    """Exception raised when an invalid ``blocked_by`` is provided."""


class SEBoardTicketLineInvalidLink(SEInvalidBoardTicketLineException):
    """Exception raised when an invalid ``link`` is provided."""


class SEBoardTicketLineInvalidRoadmapId(SEInvalidBoardTicketLineException):
    """Exception raised when an invalid ``roadmap_id`` is provided."""


class SEBoardTicketLineInvalidState(SEInvalidBoardTicketLineException):
    """Exception raised when an invalid ``state`` is provided."""


class SEBoardTicketLineInvalidTitle(SEInvalidBoardTicketLineException):
    """Exception raised when an invalid ``title`` is provided."""
