from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidActivityTicketLineException(SEInvalidModelException):
    """Exception raised when an invalid ActivityTicketLine is provided."""


class SEActivityTicketLineInvalidClaimAgeS(SEInvalidActivityTicketLineException):
    """Exception raised when an invalid ``claim_age_s`` is provided."""


class SEActivityTicketLineInvalidIdleLeftS(SEInvalidActivityTicketLineException):
    """Exception raised when an invalid ``idle_left_s`` is provided."""


class SEActivityTicketLineInvalidLink(SEInvalidActivityTicketLineException):
    """Exception raised when an invalid ``link`` is provided."""


class SEActivityTicketLineInvalidRoadmapId(SEInvalidActivityTicketLineException):
    """Exception raised when an invalid ``roadmap_id`` is provided."""


class SEActivityTicketLineInvalidState(SEInvalidActivityTicketLineException):
    """Exception raised when an invalid ``state`` is provided."""


class SEActivityTicketLineInvalidTitle(SEInvalidActivityTicketLineException):
    """Exception raised when an invalid ``title`` is provided."""
