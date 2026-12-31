from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGenerationReviewException(SEInvalidModelException):
    """Exception raised when an invalid GenerationReview is provided."""


class SEGenerationReviewInvalidAccepted(SEInvalidGenerationReviewException):
    """Exception raised when an invalid ``accepted`` is provided."""


class SEGenerationReviewInvalidUnsourced(SEInvalidGenerationReviewException):
    """Exception raised when an invalid ``unsourced`` is provided."""
