from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScreenStateException(SEInvalidModelException):
    """Exception raised when an invalid ScreenState is provided."""


class SEScreenStateInvalidDevices(SEInvalidScreenStateException):
    """Exception raised when an invalid ``devices`` is provided."""


class SEScreenStateInvalidEntities(SEInvalidScreenStateException):
    """Exception raised when an invalid ``entities`` is provided."""


class SEScreenStateInvalidImages(SEInvalidScreenStateException):
    """Exception raised when an invalid ``images`` is provided."""


class SEScreenStateInvalidLine(SEInvalidScreenStateException):
    """Exception raised when an invalid ``line`` is provided."""


class SEScreenStateInvalidLinks(SEInvalidScreenStateException):
    """Exception raised when an invalid ``links`` is provided."""


class SEScreenStateInvalidOwner(SEInvalidScreenStateException):
    """Exception raised when an invalid ``owner`` is provided."""


class SEScreenStateInvalidPage(SEInvalidScreenStateException):
    """Exception raised when an invalid ``page`` is provided."""


class SEScreenStateInvalidPersonas(SEInvalidScreenStateException):
    """Exception raised when an invalid ``personas`` is provided."""


class SEScreenStateInvalidScreen(SEInvalidScreenStateException):
    """Exception raised when an invalid ``screen`` is provided."""


class SEScreenStateInvalidState(SEInvalidScreenStateException):
    """Exception raised when an invalid ``state`` is provided."""
