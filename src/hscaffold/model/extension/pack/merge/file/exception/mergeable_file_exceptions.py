from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMergeableFileException(SEInvalidModelException):
    """Exception raised when an invalid MergeableFile is provided."""


class SEMergeableFileInvalidCommand(SEInvalidMergeableFileException):
    """Exception raised when an invalid ``command`` is provided."""


class SEMergeableFileInvalidKind(SEInvalidMergeableFileException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEMergeableFileInvalidPattern(SEInvalidMergeableFileException):
    """Exception raised when an invalid ``pattern`` is provided."""


class SEMergeableFileListWithCommand(SEInvalidMergeableFileException):
    """Exception raised when a list file names a command."""
