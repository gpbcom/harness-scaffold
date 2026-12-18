from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecInventoryItemException(SEInvalidModelException):
    """Exception raised when an invalid SpecInventoryItem is provided."""


class SESpecInventoryItemInvalidCitations(SEInvalidSpecInventoryItemException):
    """Exception raised when an invalid ``citations`` is provided."""


class SESpecInventoryItemInvalidFile(SEInvalidSpecInventoryItemException):
    """Exception raised when an invalid ``file`` is provided."""


class SESpecInventoryItemInvalidKind(SEInvalidSpecInventoryItemException):
    """Exception raised when an invalid ``kind`` is provided."""


class SESpecInventoryItemInvalidLine(SEInvalidSpecInventoryItemException):
    """Exception raised when an invalid ``line`` is provided."""


class SESpecInventoryItemInvalidName(SEInvalidSpecInventoryItemException):
    """Exception raised when an invalid ``name`` is provided."""


class SESpecInventoryItemInvalidOwner(SEInvalidSpecInventoryItemException):
    """Exception raised when an invalid ``owner`` is provided."""


class SESpecInventoryItemInvalidPack(SEInvalidSpecInventoryItemException):
    """Exception raised when an invalid ``pack`` is provided."""
