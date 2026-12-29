from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCommitVerdictException(SEInvalidModelException):
    """Exception raised when an invalid CommitVerdict is provided."""


class SECommitVerdictInvalidBuild(SEInvalidCommitVerdictException):
    """Exception raised when an invalid ``build`` is provided."""


class SECommitVerdictInvalidCommit(SEInvalidCommitVerdictException):
    """Exception raised when an invalid ``commit`` is provided."""


class SECommitVerdictInvalidNewFingerprints(SEInvalidCommitVerdictException):
    """Exception raised when an invalid ``new-fingerprints`` is provided."""


class SECommitVerdictInvalidPassed(SEInvalidCommitVerdictException):
    """Exception raised when an invalid ``passed`` is provided."""


class SECommitVerdictInvalidReason(SEInvalidCommitVerdictException):
    """Exception raised when an invalid ``reason`` is provided."""


class SECommitVerdictInvalidReleaseStatus(SEInvalidCommitVerdictException):
    """Exception raised when an invalid ``release-status`` is provided."""


class SECommitVerdictInvalidRunId(SEInvalidCommitVerdictException):
    """Exception raised when an invalid ``run-id`` is provided."""


class SECommitVerdictMismatch(SEInvalidCommitVerdictException):
    """Exception raised when the fields of a commit verdict contradict each other."""
