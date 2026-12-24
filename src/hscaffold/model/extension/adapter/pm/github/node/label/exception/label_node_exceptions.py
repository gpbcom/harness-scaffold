from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLabelNodeException(SEInvalidModelException):
    """Exception raised when an invalid LabelNode is provided."""


class SELabelNodeInvalidId(SEInvalidLabelNodeException):
    """Exception raised when an invalid ``id`` is provided."""


class SELabelNodeInvalidName(SEInvalidLabelNodeException):
    """Exception raised when an invalid ``name`` is provided."""
