from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidHomebrewArchiveException(SEInvalidModelException):
    """Base class of every exception raised while validating a Homebrew archive."""


class SEHomebrewArchiveInvalidName(SEInvalidHomebrewArchiveException):
    """Raised when ``name`` is invalid."""


class SEHomebrewArchiveInvalidPlatform(SEInvalidHomebrewArchiveException):
    """Raised when ``platform`` is invalid."""


class SEHomebrewArchiveInvalidSha256(SEInvalidHomebrewArchiveException):
    """Raised when ``sha256`` is invalid."""
