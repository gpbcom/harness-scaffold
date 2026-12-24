from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearAccountException(SEInvalidModelException):
    """Exception raised when an invalid LinearAccount is provided."""


class SELinearAccountInvalidDisplayName(SEInvalidLinearAccountException):
    """Exception raised when an invalid ``display_name`` is provided."""


class SELinearAccountInvalidEmail(SEInvalidLinearAccountException):
    """Exception raised when an invalid ``email`` is provided."""


class SELinearAccountInvalidId(SEInvalidLinearAccountException):
    """Exception raised when an invalid ``id`` is provided."""


class SELinearAccountInvalidName(SEInvalidLinearAccountException):
    """Exception raised when an invalid ``name`` is provided."""
