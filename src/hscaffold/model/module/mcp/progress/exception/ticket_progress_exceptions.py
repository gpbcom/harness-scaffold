from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTicketProgressException(SEInvalidModelException):
    """Exception raised when an invalid TicketProgress is provided."""


class SETicketProgressInvalidAssumptions(SEInvalidTicketProgressException):
    """Exception raised when an invalid ``assumptions`` is provided."""


class SETicketProgressInvalidEvents(SEInvalidTicketProgressException):
    """Exception raised when an invalid ``events`` is provided."""


class SETicketProgressInvalidFollowUps(SEInvalidTicketProgressException):
    """Exception raised when an invalid ``follow_ups`` is provided."""


class SETicketProgressInvalidTicket(SEInvalidTicketProgressException):
    """Exception raised when an invalid ``ticket`` is provided."""
