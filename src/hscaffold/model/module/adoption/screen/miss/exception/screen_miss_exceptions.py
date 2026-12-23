from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScreenMissException(SEInvalidModelException):
    """Exception raised when an invalid ScreenMiss is provided."""


class SEScreenMissInvalidAccount(SEInvalidScreenMissException):
    """Exception raised when an invalid ``account`` is provided."""


class SEScreenMissInvalidCause(SEInvalidScreenMissException):
    """Exception raised when an invalid ``cause`` is provided."""


class SEScreenMissInvalidInterface(SEInvalidScreenMissException):
    """Exception raised when an invalid ``interface`` is provided."""


class SEScreenMissInvalidRoute(SEInvalidScreenMissException):
    """Exception raised when an invalid ``route`` is provided."""


class SEScreenMissInvalidState(SEInvalidScreenMissException):
    """Exception raised when an invalid ``state`` is provided."""
