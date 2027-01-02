from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDoneVerdictException(SEInvalidModelException):
    """Exception raised when an invalid DoneVerdict is provided."""


class SEDoneVerdictEndedBeforeStarted(SEInvalidDoneVerdictException):
    """Exception raised when ``ended`` is before ``started``."""


class SEDoneVerdictInvalidDuration(SEInvalidDoneVerdictException):
    """Exception raised when an invalid ``duration_s`` is provided."""


class SEDoneVerdictInvalidEnded(SEInvalidDoneVerdictException):
    """Exception raised when an invalid ``ended`` is provided."""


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


class SEDoneVerdictInvalidSlotWait(SEInvalidDoneVerdictException):
    """Exception raised when an invalid ``slot_wait_s`` is provided."""


class SEDoneVerdictInvalidStarted(SEInvalidDoneVerdictException):
    """Exception raised when an invalid ``started`` is provided."""


class SEDoneVerdictInvalidStatus(SEInvalidDoneVerdictException):
    """Exception raised when an invalid ``status`` is provided."""


class SEDoneVerdictReasonMissing(SEInvalidDoneVerdictException):
    """Exception raised when InvalidExitCode."""


class SEDoneVerdictStatusMismatch(SEInvalidDoneVerdictException):
    """Exception raised when InvalidExitCode."""
