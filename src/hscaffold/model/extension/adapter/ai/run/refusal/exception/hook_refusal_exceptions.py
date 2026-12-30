from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHookRefusalException(SEInvalidModelException):
    """Exception raised when an invalid HookRefusal is provided."""


class SEHookRefusalInvalidHook(SEInvalidHookRefusalException):
    """Exception raised when an invalid ``hook`` is provided."""


class SEHookRefusalInvalidTool(SEInvalidHookRefusalException):
    """Exception raised when an invalid ``tool`` is provided."""
