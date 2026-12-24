from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidStatusFieldNodeException(SEInvalidModelException):
    """Exception raised when an invalid StatusFieldNode is provided."""


class SEStatusFieldNodeInvalidId(SEInvalidStatusFieldNodeException):
    """Exception raised when an invalid ``id`` is provided."""


class SEStatusFieldNodeInvalidOptions(SEInvalidStatusFieldNodeException):
    """Exception raised when an invalid ``options`` is provided."""
