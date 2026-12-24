from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAnswerCarryException(SEInvalidModelException):
    """Exception raised when an invalid AnswerCarry is provided."""


class SEAnswerCarryInvalidKey(SEInvalidAnswerCarryException):
    """Exception raised when an invalid ``key`` is provided."""


class SEAnswerCarryInvalidValue(SEInvalidAnswerCarryException):
    """Exception raised when an invalid ``value`` is provided."""
