from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFileFindingException(SEInvalidModelException):
    """Exception raised when an invalid FileFinding is provided."""


class SEFileFindingInvalidFileCount(SEInvalidFileFindingException):
    """Exception raised when an invalid ``file_count`` is provided."""


class SEFileFindingInvalidFoundBy(SEInvalidFileFindingException):
    """Exception raised when an invalid ``found_by`` is provided."""


class SEFileFindingInvalidPath(SEInvalidFileFindingException):
    """Exception raised when an invalid ``path`` is provided."""
