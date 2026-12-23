from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidVerdictRecordException(SEInvalidModelException):
    """Exception raised when an invalid VerdictRecord is provided."""


class SEVerdictRecordInvalidChecks(SEInvalidVerdictRecordException):
    """Exception raised when an invalid ``checks`` is provided."""


class SEVerdictRecordInvalidPassed(SEInvalidVerdictRecordException):
    """Exception raised when an invalid ``passed`` is provided."""


class SEVerdictRecordInvalidTicket(SEInvalidVerdictRecordException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SEVerdictRecordPassedMismatch(SEInvalidVerdictRecordException):
    """Exception raised when a VerdictRecord is inconsistent."""
