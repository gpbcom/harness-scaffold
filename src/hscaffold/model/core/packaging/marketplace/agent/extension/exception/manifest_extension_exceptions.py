from __future__ import annotations

from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidManifestExtensionException(SEInvalidModelException):
    """Base class of every exception raised while validating a ManifestExtension."""


class SEManifestExtensionInvalidNamespace(SEInvalidManifestExtensionException):
    """Raised when ``namespace`` is invalid."""


class SEManifestExtensionInvalidSettings(SEInvalidManifestExtensionException):
    """Raised when ``settings`` is invalid."""
