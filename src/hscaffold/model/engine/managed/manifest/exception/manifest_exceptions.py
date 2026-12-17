from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidManifestException(SEInvalidModelException):
    """Exception raised when an invalid Manifest is provided."""


class SEManifestDuplicatePath(SEInvalidManifestException):
    """Exception raised when two entries of ``files`` share one ``path``."""


class SEManifestInvalidEngineVersion(SEInvalidManifestException):
    """Exception raised when an invalid ``engine_version`` is provided."""


class SEManifestInvalidFiles(SEInvalidManifestException):
    """Exception raised when an invalid ``files`` is provided."""


class SEManifestInvalidManifestVersion(SEInvalidManifestException):
    """Exception raised when an invalid ``manifest_version`` is provided."""


class SEManifestInvalidRoot(SEInvalidManifestException):
    """Exception raised when an invalid ``root`` is provided."""


class SEManifestInvalidScope(SEInvalidManifestException):
    """Exception raised when an invalid ``scope`` is provided."""
