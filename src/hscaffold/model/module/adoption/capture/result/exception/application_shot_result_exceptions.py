from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidApplicationShotResultException(SEInvalidModelException):
    """Exception raised when an invalid ApplicationShotResult is provided."""


class SEApplicationShotResultInvalidAccount(SEInvalidApplicationShotResultException):
    """Exception raised when an invalid ``account`` is provided."""


class SEApplicationShotResultInvalidCause(SEInvalidApplicationShotResultException):
    """Exception raised when an invalid ``cause`` is provided."""


class SEApplicationShotResultInvalidDevice(SEInvalidApplicationShotResultException):
    """Exception raised when an invalid ``device`` is provided."""


class SEApplicationShotResultInvalidOutcome(SEInvalidApplicationShotResultException):
    """Exception raised when an invalid ``outcome`` is provided."""


class SEApplicationShotResultInvalidPath(SEInvalidApplicationShotResultException):
    """Exception raised when an invalid ``path`` is provided."""


class SEApplicationShotResultInvalidRoute(SEInvalidApplicationShotResultException):
    """Exception raised when an invalid ``route`` is provided."""


class SEApplicationShotResultInvalidScreen(SEInvalidApplicationShotResultException):
    """Exception raised when an invalid ``screen`` is provided."""


class SEApplicationShotResultInvalidState(SEInvalidApplicationShotResultException):
    """Exception raised when an invalid ``state`` is provided."""


class SEApplicationShotResultInvalidTheme(SEInvalidApplicationShotResultException):
    """Exception raised when an invalid ``theme`` is provided."""
