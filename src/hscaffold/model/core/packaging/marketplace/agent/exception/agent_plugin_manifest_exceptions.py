from __future__ import annotations

# First-party imports
from hscaffold.model.core.packaging.marketplace.manifest.exception import SEInvalidPluginManifestException


class SEInvalidAgentPluginManifestException(SEInvalidPluginManifestException):
    """Base class of every exception raised while validating an agent plugin manifest."""


class SEAgentPluginManifestInvalidExtensions(SEInvalidAgentPluginManifestException):
    """Raised when ``extensions`` is invalid."""
