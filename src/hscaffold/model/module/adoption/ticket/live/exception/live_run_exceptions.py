from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLiveRunException(SEInvalidModelException):
    """Exception raised when an invalid LiveRun is provided."""


class SELiveRunInvalidChanged(SEInvalidLiveRunException):
    """Exception raised when an invalid ``changed`` is provided."""


class SELiveRunInvalidRun(SEInvalidLiveRunException):
    """Exception raised when an invalid ``run`` is provided."""


class SELiveRunInvalidSource(SEInvalidLiveRunException):
    """Exception raised when an invalid ``source`` is provided."""


class SELiveRunInvalidTicket(SEInvalidLiveRunException):
    """Exception raised when an invalid ``ticket`` is provided."""
