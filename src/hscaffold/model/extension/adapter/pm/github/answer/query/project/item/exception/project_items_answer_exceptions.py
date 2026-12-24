from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProjectItemsAnswerException(SEInvalidModelException):
    """Exception raised when an invalid ProjectItemsAnswer is provided."""


class SEProjectItemsAnswerInvalidNode(SEInvalidProjectItemsAnswerException):
    """Exception raised when an invalid ``node`` is provided."""
