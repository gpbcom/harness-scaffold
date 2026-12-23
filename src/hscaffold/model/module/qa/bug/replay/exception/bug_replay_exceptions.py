from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBugReplayException(SEInvalidModelException):
    """Exception raised when an invalid BugReplay is provided."""


class SEBugReplayFailedThenMismatch(SEInvalidBugReplayException):
    """Exception raised when ``failed_then`` does not match ``outcome``."""


class SEBugReplayInvalidBuild(SEInvalidBugReplayException):
    """Exception raised when an invalid ``build`` is provided."""


class SEBugReplayInvalidDate(SEInvalidBugReplayException):
    """Exception raised when an invalid ``date`` is provided."""


class SEBugReplayInvalidDegraded(SEInvalidBugReplayException):
    """Exception raised when an invalid ``degraded`` is provided."""


class SEBugReplayInvalidEvidence(SEInvalidBugReplayException):
    """Exception raised when an invalid ``evidence`` is provided."""


class SEBugReplayInvalidFailedThen(SEInvalidBugReplayException):
    """Exception raised when an invalid ``failed_then`` is provided."""


class SEBugReplayInvalidOutcome(SEInvalidBugReplayException):
    """Exception raised when an invalid ``outcome`` is provided."""
