from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SECallJournalError(SEError):
    """Base class for every error raised while writing or reading the journal of the calls."""


class SECallJournalUnreadable(SECallJournalError):
    """Raised when the journal of the calls cannot be read, or holds a line that is no call."""


class SECallJournalUnwritable(SECallJournalError):
    """Raised when the journal of the calls, its folder or its lock cannot be written."""
