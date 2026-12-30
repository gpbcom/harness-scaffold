from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCallRecordException(SEInvalidModelException):
    """Exception raised when an invalid CallRecord is provided."""


class SECallRecordEndedBeforeStarted(SEInvalidCallRecordException):
    """Exception raised when ``ended`` is earlier than ``started``."""


class SECallRecordInvalidAttempts(SEInvalidCallRecordException):
    """Exception raised when an invalid ``attempts`` is provided."""


class SECallRecordInvalidCall(SEInvalidCallRecordException):
    """Exception raised when an invalid ``call`` is provided."""


class SECallRecordInvalidCommand(SEInvalidCallRecordException):
    """Exception raised when an invalid ``command`` is provided."""


class SECallRecordInvalidCost(SEInvalidCallRecordException):
    """Exception raised when an invalid ``cost`` is provided."""


class SECallRecordInvalidEnded(SEInvalidCallRecordException):
    """Exception raised when an invalid ``ended`` is provided."""


class SECallRecordInvalidError(SEInvalidCallRecordException):
    """Exception raised when an invalid ``error`` is provided."""


class SECallRecordInvalidKind(SEInvalidCallRecordException):
    """Exception raised when an invalid ``kind`` is provided."""


class SECallRecordInvalidModel(SEInvalidCallRecordException):
    """Exception raised when an invalid ``model`` is provided."""


class SECallRecordInvalidProvider(SEInvalidCallRecordException):
    """Exception raised when an invalid ``provider`` is provided."""


class SECallRecordInvalidReasoning(SEInvalidCallRecordException):
    """Exception raised when an invalid ``reasoning`` is provided."""


class SECallRecordInvalidStarted(SEInvalidCallRecordException):
    """Exception raised when an invalid ``started`` is provided."""


class SECallRecordInvalidStatus(SEInvalidCallRecordException):
    """Exception raised when an invalid ``status`` is provided."""


class SECallRecordInvalidTask(SEInvalidCallRecordException):
    """Exception raised when an invalid ``task`` is provided."""


class SECallRecordInvalidTicket(SEInvalidCallRecordException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SECallRecordInvalidTokens(SEInvalidCallRecordException):
    """Exception raised when an invalid ``tokens`` is provided."""


class SECallRecordInvalidTool(SEInvalidCallRecordException):
    """Exception raised when an invalid ``tool`` is provided."""


class SECallRecordInvalidWaitedS(SEInvalidCallRecordException):
    """Exception raised when an invalid ``waited_s`` is provided."""
