from __future__ import annotations

from hscaffold.model.extension.adapter.pm.linear.account.exception import SEInvalidLinearAccountException


class SEInvalidLinearUserException(SEInvalidLinearAccountException):
    """Exception raised when an invalid LinearUser is provided."""


class SELinearUserInvalidActive(SEInvalidLinearUserException):
    """Exception raised when an invalid ``active`` is provided."""
