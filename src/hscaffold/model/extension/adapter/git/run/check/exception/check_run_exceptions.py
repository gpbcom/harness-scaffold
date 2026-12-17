from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCheckRunException(SEInvalidModelException):
    """Exception raised when an invalid CheckRun is provided."""


class SECheckRunInvalidAddress(SEInvalidCheckRunException):
    """Exception raised when an invalid ``address`` is provided."""


class SECheckRunInvalidName(SEInvalidCheckRunException):
    """Exception raised when an invalid ``name`` is provided."""


class SECheckRunInvalidRunAt(SEInvalidCheckRunException):
    """Exception raised when an invalid ``run_at`` is provided."""


class SECheckRunInvalidState(SEInvalidCheckRunException):
    """Exception raised when an invalid ``state`` is provided."""
