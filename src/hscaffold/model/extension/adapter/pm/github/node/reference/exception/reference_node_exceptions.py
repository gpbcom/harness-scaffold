from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReferenceNodeException(SEInvalidModelException):
    """Exception raised when an invalid ReferenceNode is provided."""


class SEReferenceNodeInvalidId(SEInvalidReferenceNodeException):
    """Exception raised when an invalid ``id`` is provided."""
