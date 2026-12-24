from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAddAssigneesAnswerException(SEInvalidModelException):
    """Exception raised when an invalid AddAssigneesAnswer is provided."""


class SEAddAssigneesAnswerInvalidAddAssigneesToAssignable(SEInvalidAddAssigneesAnswerException):
    """Exception raised when an invalid ``add_assignees_to_assignable`` is provided."""
