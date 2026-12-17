from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidQuestionOptionException(SEInvalidModelException):
    """Exception raised when an invalid QuestionOption is provided."""


class SEQuestionOptionInvalidDescription(SEInvalidQuestionOptionException):
    """Exception raised when an invalid ``description`` is provided."""


class SEQuestionOptionInvalidId(SEInvalidQuestionOptionException):
    """Exception raised when an invalid ``id`` is provided."""


class SEQuestionOptionInvalidLabel(SEInvalidQuestionOptionException):
    """Exception raised when an invalid ``label`` is provided."""


class SEQuestionOptionInvalidProposedFrom(SEInvalidQuestionOptionException):
    """Exception raised when an invalid ``proposed_from`` is provided."""


class SEQuestionOptionInvalidRecommended(SEInvalidQuestionOptionException):
    """Exception raised when an invalid ``recommended`` is provided."""
