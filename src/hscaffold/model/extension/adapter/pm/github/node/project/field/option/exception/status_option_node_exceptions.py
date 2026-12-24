from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidStatusOptionNodeException(SEInvalidModelException):
    """Exception raised when an invalid StatusOptionNode is provided."""


class SEStatusOptionNodeInvalidId(SEInvalidStatusOptionNodeException):
    """Exception raised when an invalid ``id`` is provided."""


class SEStatusOptionNodeInvalidName(SEInvalidStatusOptionNodeException):
    """Exception raised when an invalid ``name`` is provided."""
