from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHookCheckException(SEInvalidModelException):
    """Exception raised when an invalid HookCheck is provided."""


class SEHookCheckInvalidCommand(SEInvalidHookCheckException):
    """Exception raised when an invalid ``command`` is provided."""


class SEHookCheckInvalidCostClass(SEInvalidHookCheckException):
    """Exception raised when an invalid ``cost_class`` is provided."""


class SEHookCheckInvalidName(SEInvalidHookCheckException):
    """Exception raised when an invalid ``name`` is provided."""


class SEHookCheckInvalidNeeds(SEInvalidHookCheckException):
    """Exception raised when an invalid ``needs`` is provided."""


class SEHookCheckInvalidPattern(SEInvalidHookCheckException):
    """Exception raised when an invalid ``pattern`` is provided."""
