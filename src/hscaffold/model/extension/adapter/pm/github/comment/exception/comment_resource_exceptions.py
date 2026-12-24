from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCommentResourceException(SEInvalidModelException):
    """Exception raised when an invalid CommentResource is provided."""


class SECommentResourceInvalidBody(SEInvalidCommentResourceException):
    """Exception raised when an invalid ``body`` is provided."""
