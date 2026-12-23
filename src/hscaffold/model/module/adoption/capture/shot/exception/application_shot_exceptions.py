from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidApplicationShotException(SEInvalidModelException):
    """Exception raised when an invalid ApplicationShot is provided."""


class SEApplicationShotInvalidAccount(SEInvalidApplicationShotException):
    """Exception raised when an invalid ``account`` is provided."""


class SEApplicationShotInvalidDevice(SEInvalidApplicationShotException):
    """Exception raised when an invalid ``device`` is provided."""


class SEApplicationShotInvalidInterface(SEInvalidApplicationShotException):
    """Exception raised when an invalid ``interface`` is provided."""


class SEApplicationShotInvalidPath(SEInvalidApplicationShotException):
    """Exception raised when an invalid ``path`` is provided."""


class SEApplicationShotInvalidRoute(SEInvalidApplicationShotException):
    """Exception raised when an invalid ``route`` is provided."""


class SEApplicationShotInvalidScreen(SEInvalidApplicationShotException):
    """Exception raised when an invalid ``screen`` is provided."""


class SEApplicationShotInvalidSources(SEInvalidApplicationShotException):
    """Exception raised when an invalid ``sources`` is provided."""


class SEApplicationShotInvalidState(SEInvalidApplicationShotException):
    """Exception raised when an invalid ``state`` is provided."""


class SEApplicationShotInvalidTheme(SEInvalidApplicationShotException):
    """Exception raised when an invalid ``theme`` is provided."""
