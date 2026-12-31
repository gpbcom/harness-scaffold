from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTicketReachException(SEInvalidModelException):
    """Exception raised when an invalid TicketReach is provided."""


class SETicketReachInvalidAddress(SEInvalidTicketReachException):
    """Exception raised when an invalid ``address`` is provided."""


class SETicketReachInvalidHint(SEInvalidTicketReachException):
    """Exception raised when an invalid ``hint`` is provided."""


class SETicketReachInvalidSkill(SEInvalidTicketReachException):
    """Exception raised when an invalid ``skill`` is provided."""


class SETicketReachInvalidTicket(SEInvalidTicketReachException):
    """Exception raised when an invalid ``ticket`` is provided."""
