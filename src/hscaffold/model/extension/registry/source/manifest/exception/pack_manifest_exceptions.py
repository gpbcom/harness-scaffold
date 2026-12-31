from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackManifestException(SEInvalidModelException):
    """Exception raised when an invalid PackManifest is provided."""


class SEPackManifestInvalidEngine(SEInvalidPackManifestException):
    """Exception raised when an invalid ``engine`` is provided."""


class SEPackManifestInvalidExtends(SEInvalidPackManifestException):
    """Exception raised when an invalid ``extends`` is provided."""


class SEPackManifestInvalidHomepage(SEInvalidPackManifestException):
    """Exception raised when an invalid ``homepage`` is provided."""


class SEPackManifestInvalidKind(SEInvalidPackManifestException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEPackManifestInvalidLicence(SEInvalidPackManifestException):
    """Exception raised when an invalid ``licence`` is provided."""


class SEPackManifestInvalidName(SEInvalidPackManifestException):
    """Exception raised when an invalid ``name`` is provided."""
