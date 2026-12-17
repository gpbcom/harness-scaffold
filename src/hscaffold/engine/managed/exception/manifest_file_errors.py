from __future__ import annotations

from hscaffold.core.exception import SEError


class SEManifestFileError(SEError):
    """Base class for every error raised while reading or writing manifest.json."""


class SEManifestFileMissing(SEManifestFileError):
    """Raised when manifest.json does not exist at the path given."""


class SEManifestFileUnparsable(SEManifestFileError):
    """Raised when manifest.json is not valid JSON."""


class SEManifestFileUnreadable(SEManifestFileError):
    """Raised when manifest.json exists but cannot be read."""


class SEManifestFileUnwritable(SEManifestFileError):
    """Raised when manifest.json cannot be written."""
