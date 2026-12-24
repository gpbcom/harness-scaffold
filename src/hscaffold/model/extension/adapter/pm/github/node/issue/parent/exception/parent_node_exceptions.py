from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidParentNodeException(SEInvalidModelException):
    """Exception raised when an invalid ParentNode is provided."""


class SEParentNodeInvalidId(SEInvalidParentNodeException):
    """Exception raised when an invalid ``id`` is provided."""


class SEParentNodeInvalidTitle(SEInvalidParentNodeException):
    """Exception raised when an invalid ``title`` is provided."""
