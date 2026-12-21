from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidUnreadFileException(SEInvalidModelException):
    """Exception raised when an invalid UnreadFile is provided."""


class SEUnreadFileInvalidMessage(SEInvalidUnreadFileException):
    """Exception raised when an invalid ``message`` is provided."""


class SEUnreadFileInvalidPath(SEInvalidUnreadFileException):
    """Exception raised when an invalid ``path`` is provided."""


class SEUnreadFileInvalidReadBy(SEInvalidUnreadFileException):
    """Exception raised when an invalid ``read-by`` is provided."""


class SEUnreadFileInvalidReason(SEInvalidUnreadFileException):
    """Exception raised when an invalid ``reason`` is provided."""
