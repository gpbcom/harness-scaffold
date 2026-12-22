from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReviewRecordException(SEInvalidModelException):
    """Exception raised when an invalid ReviewRecord is provided."""


class SEReviewRecordInvalidBlocking(SEInvalidReviewRecordException):
    """Exception raised when an invalid ``blocking`` is provided."""


class SEReviewRecordInvalidFollowUps(SEInvalidReviewRecordException):
    """Exception raised when an invalid ``follow_ups`` is provided."""


class SEReviewRecordInvalidMode(SEInvalidReviewRecordException):
    """Exception raised when an invalid ``mode`` is provided."""


class SEReviewRecordInvalidRounds(SEInvalidReviewRecordException):
    """Exception raised when an invalid ``rounds`` is provided."""


class SEReviewRecordInvalidTicket(SEInvalidReviewRecordException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SEReviewRecordInvalidTree(SEInvalidReviewRecordException):
    """Exception raised when an invalid ``tree`` is provided."""


class SEReviewRecordSeverityMismatch(SEInvalidReviewRecordException):
    """Exception raised when a finding sits in the list of the other severity."""
