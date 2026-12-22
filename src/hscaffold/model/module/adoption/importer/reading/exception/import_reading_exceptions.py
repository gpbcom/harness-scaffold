from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidImportReadingException(SEInvalidModelException):
    """Exception raised when an invalid ImportReading is provided."""


class SEImportReadingInvalidChanges(SEInvalidImportReadingException):
    """Exception raised when an invalid ``changes`` is provided."""


class SEImportReadingInvalidItems(SEInvalidImportReadingException):
    """Exception raised when an invalid ``items`` is provided."""


class SEImportReadingInvalidSource(SEInvalidImportReadingException):
    """Exception raised when an invalid ``source`` is provided."""
