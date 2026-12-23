from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidVerdictCheckException(SEInvalidModelException):
    """Exception raised when an invalid VerdictCheck is provided."""


class SEVerdictCheckInvalidCommand(SEInvalidVerdictCheckException):
    """Exception raised when an invalid ``command`` is provided."""


class SEVerdictCheckInvalidExitCode(SEInvalidVerdictCheckException):
    """Exception raised when an invalid ``exit_code`` is provided."""


class SEVerdictCheckInvalidFailures(SEInvalidVerdictCheckException):
    """Exception raised when an invalid ``failures`` is provided."""


class SEVerdictCheckInvalidName(SEInvalidVerdictCheckException):
    """Exception raised when an invalid ``name`` is provided."""


class SEVerdictCheckInvalidOutput(SEInvalidVerdictCheckException):
    """Exception raised when an invalid ``output`` is provided."""


class SEVerdictCheckInvalidReason(SEInvalidVerdictCheckException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEVerdictCheckInvalidStatus(SEInvalidVerdictCheckException):
    """Exception raised when an invalid ``status`` is provided."""


class SEVerdictCheckStatusMismatch(SEInvalidVerdictCheckException):
    """Exception raised when a VerdictCheck is inconsistent."""
