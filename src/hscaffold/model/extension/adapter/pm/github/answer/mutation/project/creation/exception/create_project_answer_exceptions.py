from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCreateProjectAnswerException(SEInvalidModelException):
    """Exception raised when an invalid CreateProjectAnswer is provided."""


class SECreateProjectAnswerInvalidCreateProjectV2(SEInvalidCreateProjectAnswerException):
    """Exception raised when an invalid ``create_project_v2`` is provided."""
