from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidQuestionOptionsException(SEInvalidModelException):
    """Exception raised when an invalid QuestionOptions is provided."""


class SEQuestionOptionsInvalidOptions(SEInvalidQuestionOptionsException):
    """Exception raised when an invalid ``options`` is provided."""


class SEQuestionOptionsInvalidQuestionId(SEInvalidQuestionOptionsException):
    """Exception raised when an invalid ``question-id`` is provided."""
