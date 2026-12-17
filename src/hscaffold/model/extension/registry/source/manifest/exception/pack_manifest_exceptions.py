from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackManifestException(SEInvalidModelException):
    """Exception raised when an invalid PackManifest is provided."""


class SEPackManifestInvalidEngine(SEInvalidPackManifestException):
    """Exception raised when an invalid ``engine`` is provided."""


class SEPackManifestInvalidKind(SEInvalidPackManifestException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEPackManifestInvalidName(SEInvalidPackManifestException):
    """Exception raised when an invalid ``name`` is provided."""
