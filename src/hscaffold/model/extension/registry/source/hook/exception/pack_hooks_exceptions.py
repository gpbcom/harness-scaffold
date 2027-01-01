from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackHooksException(SEInvalidModelException):
    """Exception raised when an invalid PackHooks is provided."""


class SEPackHooksDuplicateName(SEInvalidPackHooksException):
    """Exception raised when two hooks of a pack share one name."""


class SEPackHooksInvalidHooks(SEInvalidPackHooksException):
    """Exception raised when an invalid ``hooks`` is provided."""
