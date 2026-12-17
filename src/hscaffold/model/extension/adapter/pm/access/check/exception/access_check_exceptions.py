from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAccessCheckException(SEInvalidModelException):
    """Exception raised when an invalid AccessCheck is provided."""


class SEAccessCheckInvalidAccount(SEInvalidAccessCheckException):
    """Exception raised when an invalid ``account`` is provided."""


class SEAccessCheckInvalidGranted(SEInvalidAccessCheckException):
    """Exception raised when an invalid ``granted`` is provided."""


class SEAccessCheckInvalidNeeded(SEInvalidAccessCheckException):
    """Exception raised when an invalid ``needed`` is provided."""
