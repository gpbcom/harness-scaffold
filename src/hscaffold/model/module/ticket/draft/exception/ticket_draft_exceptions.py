from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTicketDraftException(SEInvalidModelException):
    """Exception raised when an invalid TicketDraft is provided."""


class SETicketDraftInvalidAssumptions(SEInvalidTicketDraftException):
    """Exception raised when an invalid ``assumptions`` is provided."""


class SETicketDraftInvalidCriteria(SEInvalidTicketDraftException):
    """Exception raised when an invalid ``criteria`` is provided."""


class SETicketDraftInvalidDelivers(SEInvalidTicketDraftException):
    """Exception raised when an invalid ``delivers`` is provided."""


class SETicketDraftInvalidOutOfScope(SEInvalidTicketDraftException):
    """Exception raised when an invalid ``out_of_scope`` is provided."""


class SETicketDraftInvalidSections(SEInvalidTicketDraftException):
    """Exception raised when an invalid ``sections`` is provided."""
