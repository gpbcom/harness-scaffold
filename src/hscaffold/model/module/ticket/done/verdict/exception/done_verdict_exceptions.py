from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDoneVerdictException(SEInvalidModelException):
    """Exception raised when an invalid DoneVerdict is provided."""


class SEDoneVerdictInvalidEvidence(SEInvalidDoneVerdictException):
    """Exception raised when an invalid ``evidence`` is provided."""


class SEDoneVerdictInvalidExitCode(SEInvalidDoneVerdictException):
    """Exception raised when an invalid ``exit_code`` is provided."""


class SEDoneVerdictInvalidFailures(SEInvalidDoneVerdictException):
    """Exception raised when an invalid ``failures`` is provided."""


class SEDoneVerdictInvalidName(SEInvalidDoneVerdictException):
    """Exception raised when an invalid ``name`` is provided."""


class SEDoneVerdictInvalidReason(SEInvalidDoneVerdictException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEDoneVerdictInvalidStatus(SEInvalidDoneVerdictException):
    """Exception raised when an invalid ``status`` is provided."""


class SEDoneVerdictReasonMissing(SEInvalidDoneVerdictException):
    """Exception raised when InvalidExitCode."""


class SEDoneVerdictStatusMismatch(SEInvalidDoneVerdictException):
    """Exception raised when InvalidExitCode."""
