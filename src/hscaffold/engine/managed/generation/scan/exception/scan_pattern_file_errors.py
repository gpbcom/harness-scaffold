from __future__ import annotations

from hscaffold.core.exception import SEError


class SEScanPatternFileError(SEError):
    """Base class for every error raised while reading the scan patterns file."""


class SEScanPatternFileUnparsable(SEScanPatternFileError):
    """Raised when the scan patterns file is not a valid catalogue of patterns."""


class SEScanPatternFileUnreadable(SEScanPatternFileError):
    """Raised when the scan patterns file does not exist, is a folder, cannot be read or is not UTF-8."""
