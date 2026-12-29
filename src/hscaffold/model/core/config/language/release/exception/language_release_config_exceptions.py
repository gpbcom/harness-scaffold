from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidLanguageReleaseConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating the release of a ``languages`` entry."""


class SELanguageReleaseConfigInvalidFiles(SEInvalidLanguageReleaseConfigException):
    """Raised when ``languages.release.files`` is invalid."""


class SELanguageReleaseConfigInvalidPublish(SEInvalidLanguageReleaseConfigException):
    """Raised when ``languages.release.publish`` is set without a build."""
