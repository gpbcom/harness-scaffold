from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHookSetException(SEInvalidModelException):
    """Exception raised when an invalid HookSet is provided."""


class SEHookSetInvalidChecks(SEInvalidHookSetException):
    """Exception raised when an invalid ``checks`` is provided."""


class SEHookSetInvalidFormatters(SEInvalidHookSetException):
    """Exception raised when an invalid ``formatters`` is provided."""


class SEHookSetInvalidPack(SEInvalidHookSetException):
    """Exception raised when an invalid ``pack`` is provided."""
