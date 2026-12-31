from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidContradictionJudgementException(SEInvalidModelException):
    """Exception raised when an invalid ContradictionJudgement is provided."""


class SEContradictionJudgementInvalidContradiction(SEInvalidContradictionJudgementException):
    """Exception raised when an invalid ``contradiction`` is provided."""


class SEContradictionJudgementInvalidReason(SEInvalidContradictionJudgementException):
    """Exception raised when an invalid ``reason`` is provided."""
