from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRequiredChangeException(SEInvalidModelException):
    """Exception raised when an invalid RequiredChange is provided."""


class SERequiredChangeInvalidCaller(SEInvalidRequiredChangeException):
    """Exception raised when an invalid ``caller`` is provided."""


class SERequiredChangeInvalidCallerKind(SEInvalidRequiredChangeException):
    """Exception raised when an invalid ``caller_kind`` is provided."""


class SERequiredChangeInvalidContent(SEInvalidRequiredChangeException):
    """Exception raised when an invalid ``content`` is provided."""


class SERequiredChangeInvalidFile(SEInvalidRequiredChangeException):
    """Exception raised when an invalid ``file`` is provided."""


class SERequiredChangeInvalidSummary(SEInvalidRequiredChangeException):
    """Exception raised when an invalid ``summary`` is provided."""


class SERequiredChangeOutsideHarness(SEInvalidRequiredChangeException):
    """Exception raised when the file to write is outside the harness folders."""
