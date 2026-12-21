from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRunRecordException(SEInvalidModelException):
    """Exception raised when an invalid RunRecord is provided."""


class SERunRecordInvalidAttempt(SEInvalidRunRecordException):
    """Exception raised when an invalid ``attempt`` is provided."""


class SERunRecordInvalidDegraded(SEInvalidRunRecordException):
    """Exception raised when an invalid ``degraded`` is provided."""


class SERunRecordInvalidFailure(SEInvalidRunRecordException):
    """Exception raised when an invalid ``failure`` is provided."""


class SERunRecordInvalidIncidentFile(SEInvalidRunRecordException):
    """Exception raised when an invalid ``incident-file`` is provided."""


class SERunRecordInvalidReason(SEInvalidRunRecordException):
    """Exception raised when an invalid ``reason`` is provided."""


class SERunRecordInvalidRunId(SEInvalidRunRecordException):
    """Exception raised when an invalid ``run-id`` is provided."""


class SERunRecordInvalidRunInput(SEInvalidRunRecordException):
    """Exception raised when an invalid ``run-input`` is provided."""


class SERunRecordInvalidRunKey(SEInvalidRunRecordException):
    """Exception raised when an invalid ``run-key`` is provided."""


class SERunRecordInvalidStatus(SEInvalidRunRecordException):
    """Exception raised when an invalid ``status`` is provided."""


class SERunRecordNoReason(SEInvalidRunRecordException):
    """Exception raised when an aborted-isolation run has no ``reason``."""


class SERunRecordRunIdMismatch(SEInvalidRunRecordException):
    """Exception raised when ``run-id`` disagrees with the release, key or attempt of the record."""
