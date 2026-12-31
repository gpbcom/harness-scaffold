from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCommentClassificationException(SEInvalidModelException):
    """Exception raised when an invalid CommentClassification is provided."""


class SECommentClassificationInvalidReason(SEInvalidCommentClassificationException):
    """Exception raised when an invalid ``reason`` is provided."""


class SECommentClassificationInvalidVerdict(SEInvalidCommentClassificationException):
    """Exception raised when an invalid ``verdict`` is provided."""


class SECommentClassificationReasonMismatch(SEInvalidCommentClassificationException):
    """Exception raised when a reason does not fit its verdict."""
