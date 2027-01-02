from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidJournalEventException(SEInvalidModelException):
    """Exception raised when an invalid JournalEvent is provided."""


class SEJournalEventInvalidBy(SEInvalidJournalEventException):
    """Exception raised when an invalid ``by`` is provided."""


class SEJournalEventInvalidKind(SEInvalidJournalEventException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEJournalEventInvalidPid(SEInvalidJournalEventException):
    """Exception raised when an invalid ``pid`` is provided."""


class SEJournalEventInvalidReason(SEInvalidJournalEventException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEJournalEventInvalidTask(SEInvalidJournalEventException):
    """Exception raised when an invalid ``task`` is provided."""


class SEJournalEventInvalidTime(SEInvalidJournalEventException):
    """Exception raised when an invalid ``time`` is provided."""


class SEJournalEventInvalidWaited(SEInvalidJournalEventException):
    """Exception raised when an invalid ``waited_s`` is provided."""
