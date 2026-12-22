from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidEpicFactsException(SEInvalidModelException):
    """Exception raised when an invalid EpicFacts is provided."""


class SEEpicFactsDuplicateTicket(SEInvalidEpicFactsException):
    """Exception raised when a ticket is listed twice."""


class SEEpicFactsInvalidEpic(SEInvalidEpicFactsException):
    """Exception raised when an invalid ``epic`` is provided."""


class SEEpicFactsInvalidHostAvailable(SEInvalidEpicFactsException):
    """Exception raised when an invalid ``host_available`` is provided."""


class SEEpicFactsInvalidTickets(SEInvalidEpicFactsException):
    """Exception raised when an invalid ``tickets`` is provided."""
