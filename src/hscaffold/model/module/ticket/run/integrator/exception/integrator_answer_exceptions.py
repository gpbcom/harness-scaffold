from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidIntegratorAnswerException(SEInvalidModelException):
    """Exception raised when an invalid IntegratorAnswer is provided."""


class SEIntegratorAnswerInvalidAssumptions(SEInvalidIntegratorAnswerException):
    """Exception raised when an invalid ``assumptions`` is provided."""


class SEIntegratorAnswerInvalidBlockedBy(SEInvalidIntegratorAnswerException):
    """Exception raised when an invalid ``blocked_by`` is provided."""


class SEIntegratorAnswerInvalidProblem(SEInvalidIntegratorAnswerException):
    """Exception raised when an invalid ``problem`` is provided."""
