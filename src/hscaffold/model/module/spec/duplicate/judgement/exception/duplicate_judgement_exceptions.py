from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDuplicateJudgementException(SEInvalidModelException):
    """Exception raised when an invalid DuplicateJudgement is provided."""


class SEDuplicateJudgementInvalidReason(SEInvalidDuplicateJudgementException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEDuplicateJudgementInvalidSame(SEInvalidDuplicateJudgementException):
    """Exception raised when an invalid ``same`` is provided."""
