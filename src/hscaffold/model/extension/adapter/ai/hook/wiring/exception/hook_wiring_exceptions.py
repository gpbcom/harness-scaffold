from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHookWiringException(SEInvalidModelException):
    """Exception raised when an invalid HookWiring is provided."""


class SEHookWiringInvalidEvent(SEInvalidHookWiringException):
    """Exception raised when an invalid ``event`` is provided."""


class SEHookWiringInvalidMatcher(SEInvalidHookWiringException):
    """Exception raised when an invalid ``matcher`` is provided."""
