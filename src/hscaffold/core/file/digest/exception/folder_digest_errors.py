from __future__ import annotations

from hscaffold.core.exception import SEError


class SEFolderDigestError(SEError):
    """Base class for every error raised while hashing a folder."""


class SEFolderDigestLinkError(SEFolderDigestError):
    """Raised when a folder to hash holds a symbolic link."""


class SEFolderDigestReadError(SEFolderDigestError):
    """Raised when a file of a folder to hash cannot be read."""
