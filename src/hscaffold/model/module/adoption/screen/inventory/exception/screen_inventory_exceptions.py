from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScreenInventoryException(SEInvalidModelException):
    """Exception raised when an invalid ScreenInventory is provided."""


class SEScreenInventoryDuplicateScreen(SEInvalidScreenInventoryException):
    """Exception raised when two screens have the same interface and route."""


class SEScreenInventoryInvalidMisses(SEInvalidScreenInventoryException):
    """Exception raised when an invalid ``misses`` is provided."""


class SEScreenInventoryInvalidNotCaptured(SEInvalidScreenInventoryException):
    """Exception raised when an invalid ``not-captured`` is provided."""


class SEScreenInventoryInvalidScreens(SEInvalidScreenInventoryException):
    """Exception raised when an invalid ``screens`` is provided."""


class SEScreenInventoryInvalidVersion(SEInvalidScreenInventoryException):
    """Exception raised when an invalid ``version`` is provided."""
