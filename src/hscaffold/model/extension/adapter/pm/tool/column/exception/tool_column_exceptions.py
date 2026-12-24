from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidToolColumnException(SEInvalidModelException):
    """Exception raised when an invalid ToolColumn is provided."""


class SEToolColumnInvalidId(SEInvalidToolColumnException):
    """Exception raised when an invalid ``id`` is provided."""


class SEToolColumnInvalidName(SEInvalidToolColumnException):
    """Exception raised when an invalid ``name`` is provided."""
