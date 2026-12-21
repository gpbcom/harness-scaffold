from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReviewOutcomeException(SEInvalidModelException):
    """Exception raised when an invalid ReviewOutcome is provided."""


class SEReviewOutcomeInvalidAccepted(SEInvalidReviewOutcomeException):
    """Exception raised when an invalid ``accepted`` is provided."""


class SEReviewOutcomeInvalidCancelled(SEInvalidReviewOutcomeException):
    """Exception raised when an invalid ``cancelled`` is provided."""


class SEReviewOutcomeInvalidRules(SEInvalidReviewOutcomeException):
    """Exception raised when an invalid ``rules`` is provided."""


class SEReviewOutcomeInvalidWaitingItems(SEInvalidReviewOutcomeException):
    """Exception raised when an invalid ``waiting-items`` is provided."""
