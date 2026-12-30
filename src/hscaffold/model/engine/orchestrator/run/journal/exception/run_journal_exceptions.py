from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRunJournalException(SEInvalidModelException):
    """Exception raised when an invalid RunJournal is provided."""


class SERunJournalDuplicateTask(SEInvalidRunJournalException):
    """Exception raised when two entries of ``tasks`` share one ``id``."""


class SERunJournalInvalidEvents(SEInvalidRunJournalException):
    """Exception raised when an invalid ``events`` is provided."""


class SERunJournalInvalidOwnFiles(SEInvalidRunJournalException):
    """Exception raised when an invalid ``own_files`` is provided."""


class SERunJournalInvalidPlanDigest(SEInvalidRunJournalException):
    """Exception raised when an invalid ``plan_digest`` is provided."""


class SERunJournalInvalidTasks(SEInvalidRunJournalException):
    """Exception raised when an invalid ``tasks`` is provided."""


class SERunJournalInvalidTicket(SEInvalidRunJournalException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SERunJournalUnknownTask(SEInvalidRunJournalException):
    """Exception raised when a task to replace is not in ``tasks``."""
