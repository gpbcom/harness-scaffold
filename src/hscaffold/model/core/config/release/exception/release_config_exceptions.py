from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidReleaseConfigException(SEInvalidModelException):
    """Base class of every exception raised while validating ``release``."""


class SEReleaseConfigInvalidArtefacts(SEInvalidReleaseConfigException):
    """Raised when ``release.artefacts`` is invalid."""


class SEReleaseConfigInvalidArtefactsDir(SEInvalidReleaseConfigException):
    """Raised when ``release.artefacts-dir`` is invalid."""


class SEReleaseConfigInvalidDefinitionsFile(SEInvalidReleaseConfigException):
    """Raised when ``release.definitions-file`` is invalid."""
