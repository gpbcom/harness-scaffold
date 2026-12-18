from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBugOccurrenceException(SEInvalidModelException):
    """Exception raised when an invalid BugOccurrence is provided."""


class SEBugOccurrenceInvalidBuild(SEInvalidBugOccurrenceException):
    """Exception raised when an invalid ``build`` is provided."""


class SEBugOccurrenceInvalidDate(SEInvalidBugOccurrenceException):
    """Exception raised when an invalid ``date`` is provided."""


class SEBugOccurrenceInvalidRun(SEInvalidBugOccurrenceException):
    """Exception raised when an invalid ``run`` is provided."""
