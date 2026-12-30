from __future__ import annotations

from hscaffold.model.engine.managed.file.exception import SEInvalidManagedFileException


class SEInvalidManifestEntryException(SEInvalidManagedFileException):
    """Exception raised when an invalid ManifestEntry is provided."""


class SEManifestEntryInvalidHash(SEInvalidManifestEntryException):
    """Exception raised when an invalid ``hash`` is provided."""


class SEManifestEntryInvalidKeys(SEInvalidManifestEntryException):
    """Exception raised when an invalid ``keys`` is provided."""


class SEManifestEntryInvalidOwner(SEInvalidManifestEntryException):
    """Exception raised when an invalid ``owner`` is provided."""


class SEManifestEntryInvalidTeamEntry(SEInvalidManifestEntryException):
    """Exception raised when a team-owned entry names a tool, a template or an override of the engine's."""
