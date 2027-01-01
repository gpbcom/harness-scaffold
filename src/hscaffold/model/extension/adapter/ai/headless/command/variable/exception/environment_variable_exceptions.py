from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidEnvironmentVariableException(SEInvalidModelException):
    """Exception raised when an invalid EnvironmentVariable is provided."""


class SEEnvironmentVariableInvalidName(SEInvalidEnvironmentVariableException):
    """Exception raised when an invalid ``name`` is provided."""


class SEEnvironmentVariableInvalidValue(SEInvalidEnvironmentVariableException):
    """Exception raised when an invalid ``value`` is provided."""
