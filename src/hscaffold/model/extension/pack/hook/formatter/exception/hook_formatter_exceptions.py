from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHookFormatterException(SEInvalidModelException):
    """Exception raised when an invalid HookFormatter is provided."""


class SEHookFormatterInvalidCommand(SEInvalidHookFormatterException):
    """Exception raised when an invalid ``command`` is provided."""


class SEHookFormatterInvalidName(SEInvalidHookFormatterException):
    """Exception raised when an invalid ``name`` is provided."""


class SEHookFormatterInvalidNeeds(SEInvalidHookFormatterException):
    """Exception raised when an invalid ``needs`` is provided."""


class SEHookFormatterInvalidPattern(SEInvalidHookFormatterException):
    """Exception raised when an invalid ``pattern`` is provided."""
