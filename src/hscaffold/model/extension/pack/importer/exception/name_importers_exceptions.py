from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidNameImportersException(SEInvalidModelException):
    """Exception raised when an invalid NameImporters is provided."""


class SENameImportersInvalidFile(SEInvalidNameImportersException):
    """Exception raised when an invalid ``file`` is provided."""


class SENameImportersInvalidImporters(SEInvalidNameImportersException):
    """Exception raised when invalid ``importers`` are provided."""


class SENameImportersInvalidName(SEInvalidNameImportersException):
    """Exception raised when an invalid ``name`` is provided."""
