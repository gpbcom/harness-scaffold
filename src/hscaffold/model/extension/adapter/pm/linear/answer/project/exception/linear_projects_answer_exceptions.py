from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearProjectsAnswerException(SEInvalidModelException):
    """Exception raised when an invalid LinearProjectsAnswer is provided."""


class SELinearProjectsAnswerInvalidProjects(SEInvalidLinearProjectsAnswerException):
    """Exception raised when an invalid ``projects`` is provided."""
