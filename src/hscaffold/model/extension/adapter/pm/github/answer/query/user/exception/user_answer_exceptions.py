from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidUserAnswerException(SEInvalidModelException):
    """Exception raised when an invalid UserAnswer is provided."""


class SEUserAnswerInvalidUser(SEInvalidUserAnswerException):
    """Exception raised when an invalid ``user`` is provided."""
