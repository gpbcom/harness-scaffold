from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGraphTicketException(SEInvalidModelException):
    """Exception raised when an invalid GraphTicket is provided."""


class SEGraphTicketInvalidArea(SEInvalidGraphTicketException):
    """Exception raised when an invalid ``area`` is provided."""


class SEGraphTicketInvalidDeps(SEInvalidGraphTicketException):
    """Exception raised when an invalid ``deps`` is provided."""


class SEGraphTicketInvalidExternal(SEInvalidGraphTicketException):
    """Exception raised when an invalid ``external`` is provided."""


class SEGraphTicketInvalidField(SEInvalidGraphTicketException):
    """Exception raised when an invalid ``field`` is provided."""


class SEGraphTicketInvalidId(SEInvalidGraphTicketException):
    """Exception raised when an invalid ``id`` is provided."""


class SEGraphTicketInvalidSize(SEInvalidGraphTicketException):
    """Exception raised when an invalid ``size`` is provided."""


class SEGraphTicketInvalidSprint(SEInvalidGraphTicketException):
    """Exception raised when an invalid ``sprint`` is provided."""
