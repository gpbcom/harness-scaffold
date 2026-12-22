from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReviewAnswerException(SEInvalidModelException):
    """Exception raised when an invalid ReviewAnswer is provided."""


class SEReviewAnswerInvalidFindings(SEInvalidReviewAnswerException):
    """Exception raised when an invalid ``findings`` is provided."""


class SEReviewAnswerInvalidVerdict(SEInvalidReviewAnswerException):
    """Exception raised when an invalid ``verdict`` is provided."""


class SEReviewAnswerVerdictMismatch(SEInvalidReviewAnswerException):
    """Exception raised when the ``verdict`` contradicts the findings."""
