from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearUsersAnswerException(SEInvalidModelException):
    """Exception raised when an invalid LinearUsersAnswer is provided."""


class SELinearUsersAnswerInvalidUsers(SEInvalidLinearUsersAnswerException):
    """Exception raised when an invalid ``users`` is provided."""
