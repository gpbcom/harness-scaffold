from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidInferenceAnswerException(SEInvalidModelException):
    """Exception raised when an invalid InferenceAnswer is provided."""


class SEInferenceAnswerInvalidConventions(SEInvalidInferenceAnswerException):
    """Exception raised when an invalid ``conventions`` is provided."""
