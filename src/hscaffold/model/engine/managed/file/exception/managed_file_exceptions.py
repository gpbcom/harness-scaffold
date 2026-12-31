from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidManagedFileException(SEInvalidModelException):
    """Exception raised when an invalid ManagedFile is provided."""


class SEManagedFileInvalidKind(SEInvalidManagedFileException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEManagedFileInvalidLayers(SEInvalidManagedFileException):
    """Exception raised when an invalid ``layers`` is provided."""


class SEManagedFileInvalidOverride(SEInvalidManagedFileException):
    """Exception raised when an invalid ``override`` is provided."""


class SEManagedFileInvalidPath(SEInvalidManagedFileException):
    """Exception raised when an invalid ``path`` is provided."""


class SEManagedFileInvalidTemplate(SEInvalidManagedFileException):
    """Exception raised when an invalid ``template`` is provided."""


class SEManagedFileInvalidTool(SEInvalidManagedFileException):
    """Exception raised when an invalid ``tool`` is provided."""
