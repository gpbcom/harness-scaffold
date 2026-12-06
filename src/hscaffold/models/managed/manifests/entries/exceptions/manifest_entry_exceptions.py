from __future__ import annotations

from hscaffold.models.managed.managed_files.exceptions import SEInvalidManagedFileException


class SEInvalidManifestEntryException(SEInvalidManagedFileException):
    """Exception raised when an invalid ManifestEntry is provided."""


class SEManifestEntryInvalidHash(SEInvalidManifestEntryException):
    """Exception raised when an invalid ``hash`` is provided."""
