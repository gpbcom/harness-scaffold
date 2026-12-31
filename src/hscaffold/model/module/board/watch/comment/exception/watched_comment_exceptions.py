from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidWatchedCommentException(SEInvalidModelException):
    """Exception raised when an invalid WatchedComment is provided."""


class SEWatchedCommentInvalidAllowed(SEInvalidWatchedCommentException):
    """Exception raised when an invalid ``allowed`` is provided."""


class SEWatchedCommentInvalidAuthor(SEInvalidWatchedCommentException):
    """Exception raised when an invalid ``author`` is provided."""


class SEWatchedCommentInvalidBodySha(SEInvalidWatchedCommentException):
    """Exception raised when an invalid ``body_sha`` is provided."""


class SEWatchedCommentInvalidFixSha(SEInvalidWatchedCommentException):
    """Exception raised when an invalid ``fix_sha`` is provided."""


class SEWatchedCommentInvalidId(SEInvalidWatchedCommentException):
    """Exception raised when an invalid ``id`` is provided."""


class SEWatchedCommentInvalidLine(SEInvalidWatchedCommentException):
    """Exception raised when an invalid ``line`` is provided."""


class SEWatchedCommentInvalidOutcome(SEInvalidWatchedCommentException):
    """Exception raised when an invalid ``outcome`` is provided."""


class SEWatchedCommentInvalidPath(SEInvalidWatchedCommentException):
    """Exception raised when an invalid ``path`` is provided."""


class SEWatchedCommentInvalidReason(SEInvalidWatchedCommentException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEWatchedCommentInvalidVerdict(SEInvalidWatchedCommentException):
    """Exception raised when an invalid ``verdict`` is provided."""


class SEWatchedCommentLineWithoutPath(SEInvalidWatchedCommentException):
    """Exception raised when a comment has a line and no path."""


class SEWatchedCommentVerdictMissing(SEInvalidWatchedCommentException):
    """Exception raised when a comment that is not pending has no verdict."""
