from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReviewCommentException(SEInvalidModelException):
    """Exception raised when an invalid ReviewComment is provided."""


class SEReviewCommentInvalidAuthor(SEInvalidReviewCommentException):
    """Exception raised when an invalid ``author`` is provided."""


class SEReviewCommentInvalidBody(SEInvalidReviewCommentException):
    """Exception raised when an invalid ``body`` is provided."""


class SEReviewCommentInvalidChangedAt(SEInvalidReviewCommentException):
    """Exception raised when an invalid ``changed_at`` is provided."""


class SEReviewCommentInvalidEdited(SEInvalidReviewCommentException):
    """Exception raised when an invalid ``edited`` is provided."""


class SEReviewCommentInvalidId(SEInvalidReviewCommentException):
    """Exception raised when an invalid ``id`` is provided."""


class SEReviewCommentInvalidLine(SEInvalidReviewCommentException):
    """Exception raised when an invalid ``line`` is provided."""


class SEReviewCommentInvalidPath(SEInvalidReviewCommentException):
    """Exception raised when an invalid ``path`` is provided."""


class SEReviewCommentInvalidPostedAt(SEInvalidReviewCommentException):
    """Exception raised when an invalid ``posted_at`` is provided."""


class SEReviewCommentInvalidThread(SEInvalidReviewCommentException):
    """Exception raised when an invalid ``thread`` is provided."""


class SEReviewCommentLineWithoutPath(SEInvalidReviewCommentException):
    """Exception raised when a ``line`` is given without a ``path``."""
