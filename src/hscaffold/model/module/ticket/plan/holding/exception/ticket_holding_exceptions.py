from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTicketHoldingException(SEInvalidModelException):
    """Exception raised when an invalid TicketHolding is provided."""


class SETicketHoldingInvalidFiles(SEInvalidTicketHoldingException):
    """Exception raised when an invalid ``files`` is provided."""


class SETicketHoldingInvalidTicket(SEInvalidTicketHoldingException):
    """Exception raised when an invalid ``ticket`` is provided."""
