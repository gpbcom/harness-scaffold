from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidToolLabelException(SEInvalidModelException):
    """Exception raised when an invalid ToolLabel is provided."""


class SEToolLabelInvalidId(SEInvalidToolLabelException):
    """Exception raised when an invalid ``id`` is provided."""


class SEToolLabelInvalidName(SEInvalidToolLabelException):
    """Exception raised when an invalid ``name`` is provided."""
