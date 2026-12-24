from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRepositoryIssuesAnswerException(SEInvalidModelException):
    """Exception raised when an invalid RepositoryIssuesAnswer is provided."""


class SERepositoryIssuesAnswerInvalidRepository(SEInvalidRepositoryIssuesAnswerException):
    """Exception raised when an invalid ``repository`` is provided."""
