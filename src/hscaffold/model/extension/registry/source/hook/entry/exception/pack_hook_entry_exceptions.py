from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackHookEntryException(SEInvalidModelException):
    """Exception raised when an invalid PackHookEntry is provided."""


class SEPackHookEntryInvalidCommand(SEInvalidPackHookEntryException):
    """Exception raised when an invalid ``command`` is provided."""


class SEPackHookEntryInvalidEvent(SEInvalidPackHookEntryException):
    """Exception raised when an invalid ``event`` is provided."""


class SEPackHookEntryInvalidMatcher(SEInvalidPackHookEntryException):
    """Exception raised when an invalid ``matcher`` is provided."""


class SEPackHookEntryInvalidName(SEInvalidPackHookEntryException):
    """Exception raised when an invalid ``name`` is provided."""


class SEPackHookEntryInvalidTimeout(SEInvalidPackHookEntryException):
    """Exception raised when an invalid ``timeout-s`` is provided."""
