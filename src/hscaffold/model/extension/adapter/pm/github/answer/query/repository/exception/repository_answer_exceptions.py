from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRepositoryAnswerException(SEInvalidModelException):
    """Exception raised when an invalid RepositoryAnswer is provided."""


class SERepositoryAnswerInvalidRepository(SEInvalidRepositoryAnswerException):
    """Exception raised when an invalid ``repository`` is provided."""
