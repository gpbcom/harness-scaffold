from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidExplanationAnswerException(SEInvalidModelException):
    """Exception raised when an invalid ExplanationAnswer is provided."""


class SEExplanationAnswerInvalidExplain(SEInvalidExplanationAnswerException):
    """Exception raised when an invalid ``explain`` is provided."""


class SEExplanationAnswerInvalidImplementation(SEInvalidExplanationAnswerException):
    """Exception raised when an invalid ``implementation`` is provided."""
