from __future__ import annotations

from hscaffold.model.engine.managed.file.exception import SEInvalidManagedFileException


class SEInvalidManifestEntryException(SEInvalidManagedFileException):
    """Exception raised when an invalid ManifestEntry is provided."""


class SEManifestEntryInvalidHash(SEInvalidManifestEntryException):
    """Exception raised when an invalid ``hash`` is provided."""
