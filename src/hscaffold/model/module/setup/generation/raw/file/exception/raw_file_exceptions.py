from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRawFileException(SEInvalidModelException):
    """Exception raised when an invalid RawFile is provided."""


class SERawFileInvalidKind(SEInvalidRawFileException):
    """Exception raised when an invalid ``kind`` is provided."""


class SERawFileInvalidPath(SEInvalidRawFileException):
    """Exception raised when an invalid ``path`` is provided."""


class SERawFileInvalidTemplate(SEInvalidRawFileException):
    """Exception raised when an invalid ``template`` is provided."""


class SERawFileInvalidText(SEInvalidRawFileException):
    """Exception raised when an invalid ``text`` is provided."""


class SERawFileInvalidTool(SEInvalidRawFileException):
    """Exception raised when an invalid ``tool`` is provided."""
