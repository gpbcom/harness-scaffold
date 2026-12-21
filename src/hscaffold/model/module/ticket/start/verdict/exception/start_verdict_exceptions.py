from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidStartVerdictException(SEInvalidModelException):
    """Exception raised when an invalid StartVerdict is provided."""


class SEStartVerdictInvalidPlace(SEInvalidStartVerdictException):
    """Exception raised when an invalid ``place`` is provided."""


class SEStartVerdictInvalidReasons(SEInvalidStartVerdictException):
    """Exception raised when an invalid ``reasons`` is provided."""


class SEStartVerdictInvalidState(SEInvalidStartVerdictException):
    """Exception raised when an invalid ``state`` is provided."""


class SEStartVerdictInvalidTicket(SEInvalidStartVerdictException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SEStartVerdictPlaceMismatch(SEInvalidStartVerdictException):
    """Exception raised when a worktree place goes with a state other than ready."""


class SEStartVerdictReasonMissing(SEInvalidStartVerdictException):
    """Exception raised when a held verdict has no reason."""
