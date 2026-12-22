from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReviewFindingException(SEInvalidModelException):
    """Exception raised when an invalid ReviewFinding is provided."""


class SEReviewFindingInvalidFile(SEInvalidReviewFindingException):
    """Exception raised when an invalid ``file`` is provided."""


class SEReviewFindingInvalidLens(SEInvalidReviewFindingException):
    """Exception raised when an invalid ``lens`` is provided."""


class SEReviewFindingInvalidLine(SEInvalidReviewFindingException):
    """Exception raised when an invalid ``line`` is provided."""


class SEReviewFindingInvalidSeverity(SEInvalidReviewFindingException):
    """Exception raised when an invalid ``severity`` is provided."""


class SEReviewFindingInvalidText(SEInvalidReviewFindingException):
    """Exception raised when an invalid ``text`` is provided."""


class SEReviewFindingLineWithoutFile(SEInvalidReviewFindingException):
    """Exception raised when a ``line`` is given without a ``file``."""
