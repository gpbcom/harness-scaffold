from __future__ import annotations

from hscaffold.core.exception import SEError


class SETextFileError(SEError):
    """Base class for every error raised while reading or writing a text file."""


class SETextFileUnreadable(SETextFileError):
    """Raised when a text file does not exist, is a folder, cannot be read or is not UTF-8."""


class SETextFileUnwritable(SETextFileError):
    """Raised when a text file cannot be written."""
