from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidStatusValueNodeException(SEInvalidModelException):
    """Exception raised when an invalid StatusValueNode is provided."""


class SEStatusValueNodeInvalidName(SEInvalidStatusValueNodeException):
    """Exception raised when an invalid ``name`` is provided."""
