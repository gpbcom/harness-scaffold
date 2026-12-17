from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFileChangeException(SEInvalidModelException):
    """Exception raised when an invalid FileChange is provided."""


class SEFileChangeInvalidKind(SEInvalidFileChangeException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEFileChangeInvalidPath(SEInvalidFileChangeException):
    """Exception raised when an invalid ``path`` is provided."""


class SEFileChangeInvalidReason(SEInvalidFileChangeException):
    """Exception raised when an invalid ``reason`` is provided."""
