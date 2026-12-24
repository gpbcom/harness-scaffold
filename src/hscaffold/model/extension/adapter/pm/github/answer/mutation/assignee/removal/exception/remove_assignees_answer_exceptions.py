from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRemoveAssigneesAnswerException(SEInvalidModelException):
    """Exception raised when an invalid RemoveAssigneesAnswer is provided."""


class SERemoveAssigneesAnswerInvalidRemoveAssigneesFromAssignable(SEInvalidRemoveAssigneesAnswerException):
    """Exception raised when an invalid ``remove_assignees_from_assignable`` is provided."""
