from __future__ import annotations

from hscaffold.exceptions import SEInvalidModelException


class SEInvalidToolAccountException(SEInvalidModelException):
    """Exception raised when an invalid ToolAccount is provided."""


class SEToolAccountInvalidDisplayName(SEInvalidToolAccountException):
    """Exception raised when an invalid ``display_name`` is provided."""


class SEToolAccountInvalidHandle(SEInvalidToolAccountException):
    """Exception raised when an invalid ``handle`` is provided."""


class SEToolAccountInvalidId(SEInvalidToolAccountException):
    """Exception raised when an invalid ``id`` is provided."""
