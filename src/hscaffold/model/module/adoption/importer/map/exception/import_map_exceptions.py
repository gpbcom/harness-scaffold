from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidImportMapException(SEInvalidModelException):
    """Exception raised when an invalid ImportMap is provided."""


class SEImportMapInvalidAliases(SEInvalidImportMapException):
    """Exception raised when an invalid ``aliases`` is provided."""


class SEImportMapInvalidChanges(SEInvalidImportMapException):
    """Exception raised when an invalid ``changes`` is provided."""


class SEImportMapInvalidPages(SEInvalidImportMapException):
    """Exception raised when an invalid ``pages`` is provided."""


class SEImportMapInvalidSource(SEInvalidImportMapException):
    """Exception raised when an invalid ``source`` is provided."""


class SEImportMapUnknownPage(SEInvalidImportMapException):
    """Exception raised when an alias names a page that is not in ``pages``."""
