from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReviewDecisionException(SEInvalidModelException):
    """Exception raised when an invalid ReviewDecision is provided."""


class SEReviewDecisionInvalidDecidedBy(SEInvalidReviewDecisionException):
    """Exception raised when an invalid ``decided-by`` is provided."""


class SEReviewDecisionInvalidEditedStatement(SEInvalidReviewDecisionException):
    """Exception raised when an invalid ``edited-statement`` is provided."""


class SEReviewDecisionInvalidId(SEInvalidReviewDecisionException):
    """Exception raised when an invalid ``id`` is provided."""


class SEReviewDecisionInvalidStatement(SEInvalidReviewDecisionException):
    """Exception raised when an invalid ``statement`` is provided."""


class SEReviewDecisionInvalidStatus(SEInvalidReviewDecisionException):
    """Exception raised when an invalid ``status`` is provided."""
