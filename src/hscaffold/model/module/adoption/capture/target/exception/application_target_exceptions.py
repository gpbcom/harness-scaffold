from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidApplicationTargetException(SEInvalidModelException):
    """Exception raised when an invalid ApplicationTarget is provided."""


class SEApplicationTargetInvalidAccount(SEInvalidApplicationTargetException):
    """Exception raised when an invalid ``account`` is provided."""


class SEApplicationTargetInvalidInterface(SEInvalidApplicationTargetException):
    """Exception raised when an invalid ``interface`` is provided."""


class SEApplicationTargetInvalidRoute(SEInvalidApplicationTargetException):
    """Exception raised when an invalid ``route`` is provided."""


class SEApplicationTargetInvalidScreen(SEInvalidApplicationTargetException):
    """Exception raised when an invalid ``screen`` is provided."""


class SEApplicationTargetInvalidState(SEInvalidApplicationTargetException):
    """Exception raised when an invalid ``state`` is provided."""
