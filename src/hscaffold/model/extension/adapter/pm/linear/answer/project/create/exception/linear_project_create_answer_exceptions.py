from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearProjectCreateAnswerException(SEInvalidModelException):
    """Exception raised when an invalid LinearProjectCreateAnswer is provided."""


class SELinearProjectCreateAnswerInvalidProjectCreate(SEInvalidLinearProjectCreateAnswerException):
    """Exception raised when an invalid ``project_create`` is provided."""
