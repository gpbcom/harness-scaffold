from __future__ import annotations

from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidFreshnessFindingException(SEInvalidModelException):
    """Exception raised when an invalid FreshnessFinding is provided."""


class SEFreshnessFindingInvalidCheck(SEInvalidFreshnessFindingException):
    """Exception raised when an invalid ``check`` is provided."""


class SEFreshnessFindingInvalidDevice(SEInvalidFreshnessFindingException):
    """Exception raised when an invalid ``device`` is provided."""


class SEFreshnessFindingInvalidHint(SEInvalidFreshnessFindingException):
    """Exception raised when an invalid ``hint`` is provided."""


class SEFreshnessFindingInvalidMessage(SEInvalidFreshnessFindingException):
    """Exception raised when an invalid ``message`` is provided."""


class SEFreshnessFindingInvalidPath(SEInvalidFreshnessFindingException):
    """Exception raised when an invalid ``path`` is provided."""


class SEFreshnessFindingInvalidPersona(SEInvalidFreshnessFindingException):
    """Exception raised when an invalid ``persona`` is provided."""


class SEFreshnessFindingInvalidProblem(SEInvalidFreshnessFindingException):
    """Exception raised when an invalid ``problem`` is provided."""


class SEFreshnessFindingInvalidScreen(SEInvalidFreshnessFindingException):
    """Exception raised when an invalid ``screen`` is provided."""


class SEFreshnessFindingInvalidState(SEInvalidFreshnessFindingException):
    """Exception raised when an invalid ``state`` is provided."""


class SEFreshnessFindingInvalidStatus(SEInvalidFreshnessFindingException):
    """Exception raised when an invalid ``status`` is provided."""


class SEFreshnessFindingInvalidTheme(SEInvalidFreshnessFindingException):
    """Exception raised when an invalid ``theme`` is provided."""
