from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCarriedTicketException(SEInvalidModelException):
    """Exception raised when an invalid CarriedTicket is provided."""


class SECarriedTicketInvalidCard(SEInvalidCarriedTicketException):
    """Exception raised when an invalid ``card`` is provided."""


class SECarriedTicketInvalidCarried(SEInvalidCarriedTicketException):
    """Exception raised when an invalid ``carried`` is provided."""


class SECarriedTicketInvalidDone(SEInvalidCarriedTicketException):
    """Exception raised when an invalid ``done`` is provided."""


class SECarriedTicketInvalidFolder(SEInvalidCarriedTicketException):
    """Exception raised when an invalid ``folder`` is provided."""


class SECarriedTicketInvalidIntegrated(SEInvalidCarriedTicketException):
    """Exception raised when an invalid ``integrated`` is provided."""


class SECarriedTicketInvalidNextCommand(SEInvalidCarriedTicketException):
    """Exception raised when an invalid ``next_command`` is provided."""


class SECarriedTicketInvalidOwnFiles(SEInvalidCarriedTicketException):
    """Exception raised when an invalid ``own_files`` is provided."""


class SECarriedTicketInvalidPullRequest(SEInvalidCarriedTicketException):
    """Exception raised when an invalid ``pull_request`` is provided."""


class SECarriedTicketInvalidSource(SEInvalidCarriedTicketException):
    """Exception raised when an invalid ``source`` is provided."""


class SECarriedTicketInvalidStage(SEInvalidCarriedTicketException):
    """Exception raised when an invalid ``stage`` is provided."""


class SECarriedTicketInvalidTasks(SEInvalidCarriedTicketException):
    """Exception raised when an invalid ``tasks`` is provided."""


class SECarriedTicketInvalidTicket(SEInvalidCarriedTicketException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SECarriedTicketInvalidTitle(SEInvalidCarriedTicketException):
    """Exception raised when an invalid ``title`` is provided."""


class SECarriedTicketTooManyIntegrated(SEInvalidCarriedTicketException):
    """Exception raised when more tasks are integrated than the plan holds."""
