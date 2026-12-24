from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidOwnerScreensException(SEInvalidModelException):
    """Exception raised when an invalid OwnerScreens is provided."""


class SEOwnerScreensInvalidItems(SEInvalidOwnerScreensException):
    """Exception raised when an invalid ``items`` is provided."""


class SEOwnerScreensInvalidOwner(SEInvalidOwnerScreensException):
    """Exception raised when an invalid ``owner`` is provided."""


class SEOwnerScreensOwnerMismatch(SEInvalidOwnerScreensException):
    """Exception raised when an item has another owner than its list."""
