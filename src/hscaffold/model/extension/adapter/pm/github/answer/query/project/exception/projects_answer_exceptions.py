from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProjectsAnswerException(SEInvalidModelException):
    """Exception raised when an invalid ProjectsAnswer is provided."""


class SEProjectsAnswerInvalidRepositoryOwner(SEInvalidProjectsAnswerException):
    """Exception raised when an invalid ``repository_owner`` is provided."""
