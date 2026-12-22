from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPhaseFactsException(SEInvalidModelException):
    """Exception raised when an invalid PhaseFacts is provided."""


class SEPhaseFactsDuplicateTicket(SEInvalidPhaseFactsException):
    """Exception raised when a ticket is listed twice."""


class SEPhaseFactsInvalidHostAvailable(SEInvalidPhaseFactsException):
    """Exception raised when an invalid ``host_available`` is provided."""


class SEPhaseFactsInvalidPhase(SEInvalidPhaseFactsException):
    """Exception raised when an invalid ``phase`` is provided."""


class SEPhaseFactsInvalidTickets(SEInvalidPhaseFactsException):
    """Exception raised when an invalid ``tickets`` is provided."""
