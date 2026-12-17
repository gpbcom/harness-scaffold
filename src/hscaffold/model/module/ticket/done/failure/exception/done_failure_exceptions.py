from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDoneFailureException(SEInvalidModelException):
    """Exception raised when an invalid DoneFailure is provided."""


class SEDoneFailureInvalidFile(SEInvalidDoneFailureException):
    """Exception raised when an invalid ``file`` is provided."""


class SEDoneFailureInvalidLine(SEInvalidDoneFailureException):
    """Exception raised when an invalid ``line`` is provided."""


class SEDoneFailureInvalidMessage(SEInvalidDoneFailureException):
    """Exception raised when an invalid ``message`` is provided."""


class SEDoneFailureLineWithoutFile(SEInvalidDoneFailureException):
    """Exception raised when a ``line`` is given without a ``file``."""
