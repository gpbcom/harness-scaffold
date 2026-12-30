from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidVerdictRecordException(SEInvalidModelException):
    """Exception raised when an invalid VerdictRecord is provided."""


class SEVerdictRecordInvalidBaseCommit(SEInvalidVerdictRecordException):
    """Exception raised when an invalid ``base_commit`` is provided."""


class SEVerdictRecordInvalidChecks(SEInvalidVerdictRecordException):
    """Exception raised when an invalid ``checks`` is provided."""


class SEVerdictRecordInvalidCode(SEInvalidVerdictRecordException):
    """Exception raised when an invalid ``code`` is provided."""


class SEVerdictRecordInvalidFiles(SEInvalidVerdictRecordException):
    """Exception raised when an invalid ``files`` is provided."""


class SEVerdictRecordInvalidPassed(SEInvalidVerdictRecordException):
    """Exception raised when an invalid ``passed`` is provided."""


class SEVerdictRecordInvalidTicket(SEInvalidVerdictRecordException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SEVerdictRecordPassedMismatch(SEInvalidVerdictRecordException):
    """Exception raised when a VerdictRecord is inconsistent."""
