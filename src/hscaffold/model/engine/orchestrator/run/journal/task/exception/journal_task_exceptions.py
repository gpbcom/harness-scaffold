from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidJournalTaskException(SEInvalidModelException):
    """Exception raised when an invalid JournalTask is provided."""


class SEJournalTaskEndedBeforeStarted(SEInvalidJournalTaskException):
    """Exception raised when ``ended`` is earlier than ``started``."""


class SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException):
    """Exception raised when an invalid ``credit_wait`` is provided."""


class SEJournalTaskInvalidDefinition(SEInvalidJournalTaskException):
    """Exception raised when an invalid ``definition`` is provided."""


class SEJournalTaskInvalidDigest(SEInvalidJournalTaskException):
    """Exception raised when an invalid ``digest`` is provided."""


class SEJournalTaskInvalidEnded(SEInvalidJournalTaskException):
    """Exception raised when an invalid ``ended`` is provided."""


class SEJournalTaskInvalidHandoff(SEInvalidJournalTaskException):
    """Exception raised when an invalid ``handoff`` is provided."""


class SEJournalTaskInvalidId(SEInvalidJournalTaskException):
    """Exception raised when an invalid ``id`` is provided."""


class SEJournalTaskInvalidShaping(SEInvalidJournalTaskException):
    """Exception raised when an invalid ``shaping`` is provided."""


class SEJournalTaskInvalidStarted(SEInvalidJournalTaskException):
    """Exception raised when an invalid ``started`` is provided."""


class SEJournalTaskInvalidState(SEInvalidJournalTaskException):
    """Exception raised when an invalid ``state`` is provided."""


class SEJournalTaskInvalidTool(SEInvalidJournalTaskException):
    """Exception raised when an invalid ``tool`` is provided."""


class SEJournalTaskMissingHandoff(SEInvalidJournalTaskException):
    """Exception raised when a handed-off or integrated task has no ``handoff``."""


class SEJournalTaskMissingStarted(SEInvalidJournalTaskException):
    """Exception raised when a running task has no ``started``."""
