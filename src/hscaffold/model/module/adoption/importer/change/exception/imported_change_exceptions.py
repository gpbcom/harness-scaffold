from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidImportedChangeException(SEInvalidModelException):
    """Exception raised when an invalid ImportedChange is provided."""


class SEImportedChangeInvalidAdded(SEInvalidImportedChangeException):
    """Exception raised when an invalid ``added`` is provided."""


class SEImportedChangeInvalidFile(SEInvalidImportedChangeException):
    """Exception raised when an invalid ``file`` is provided."""


class SEImportedChangeInvalidModified(SEInvalidImportedChangeException):
    """Exception raised when an invalid ``modified`` is provided."""


class SEImportedChangeInvalidName(SEInvalidImportedChangeException):
    """Exception raised when an invalid ``name`` is provided."""


class SEImportedChangeInvalidRemoved(SEInvalidImportedChangeException):
    """Exception raised when an invalid ``removed`` is provided."""


class SEImportedChangeNoItem(SEInvalidImportedChangeException):
    """Exception raised when a change holds no added, modified or removed item."""
