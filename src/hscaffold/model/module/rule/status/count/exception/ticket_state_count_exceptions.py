from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTicketStateCountException(SEInvalidModelException):
    """Exception raised when an invalid TicketStateCount is provided."""


class SETicketStateCountInvalidCount(SEInvalidTicketStateCountException):
    """Exception raised when an invalid ``count`` is provided."""


class SETicketStateCountInvalidState(SEInvalidTicketStateCountException):
    """Exception raised when an invalid ``state`` is provided."""
