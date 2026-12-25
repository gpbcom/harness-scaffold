from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidPluginManifestException(SEInvalidModelException):
    """Base class of every exception raised while validating a plugin manifest."""


class SEPluginManifestInvalidDescription(SEInvalidPluginManifestException):
    """Raised when ``description`` is invalid."""


class SEPluginManifestInvalidHomepage(SEInvalidPluginManifestException):
    """Raised when ``homepage`` is invalid."""


class SEPluginManifestInvalidLicense(SEInvalidPluginManifestException):
    """Raised when ``license`` is invalid."""


class SEPluginManifestInvalidName(SEInvalidPluginManifestException):
    """Raised when ``name`` is invalid."""


class SEPluginManifestInvalidRepository(SEInvalidPluginManifestException):
    """Raised when ``repository`` is invalid."""


class SEPluginManifestInvalidVersion(SEInvalidPluginManifestException):
    """Raised when ``version`` is invalid."""
