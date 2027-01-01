from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGateAnswerException(SEInvalidModelException):
    """Exception raised when an invalid GateAnswer is provided."""


class SEGateAnswerInvalidDecision(SEInvalidGateAnswerException):
    """Exception raised when an invalid ``decision`` is provided."""


class SEGateAnswerInvalidNumber(SEInvalidGateAnswerException):
    """Exception raised when an invalid ``number`` is provided."""
