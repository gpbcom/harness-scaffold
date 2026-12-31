from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSessionCapException(SEInvalidModelException):
    """Exception raised when an invalid SessionCap is provided."""


class SESessionCapInvalidCapBytes(SEInvalidSessionCapException):
    """Exception raised when an invalid ``cap_bytes`` is provided."""


class SESessionCapInvalidPath(SEInvalidSessionCapException):
    """Exception raised when an invalid ``path`` is provided."""


class SESessionCapInvalidTool(SEInvalidSessionCapException):
    """Exception raised when an invalid ``tool`` is provided."""
