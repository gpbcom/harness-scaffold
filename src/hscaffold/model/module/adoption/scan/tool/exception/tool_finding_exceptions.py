from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidToolFindingException(SEInvalidModelException):
    """Exception raised when an invalid ToolFinding is provided."""


class SEToolFindingInvalidFiles(SEInvalidToolFindingException):
    """Exception raised when an invalid ``files`` is provided."""


class SEToolFindingInvalidId(SEInvalidToolFindingException):
    """Exception raised when an invalid ``id`` is provided."""


class SEToolFindingInvalidName(SEInvalidToolFindingException):
    """Exception raised when an invalid ``name`` is provided."""
