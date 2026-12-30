from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRunStatusException(SEInvalidModelException):
    """Exception raised when an invalid RunStatus is provided."""


class SERunStatusInvalidReason(SEInvalidRunStatusException):
    """Exception raised when an invalid ``reason`` is provided."""


class SERunStatusInvalidSilent(SEInvalidRunStatusException):
    """Exception raised when an invalid ``silent_s`` is provided."""


class SERunStatusInvalidState(SEInvalidRunStatusException):
    """Exception raised when an invalid ``state`` is provided."""


class SERunStatusInvalidStopped(SEInvalidRunStatusException):
    """Exception raised when an invalid ``stopped_s`` is provided."""


class SERunStatusInvalidTicketId(SEInvalidRunStatusException):
    """Exception raised when an invalid ``ticket_id`` is provided."""
