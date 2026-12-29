from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidReleaseArtefactConfigException(SEInvalidModelException):
    """Base class of every exception raised while validating an item of ``release.artefacts``."""


class SEReleaseArtefactConfigInvalidCommand(SEInvalidReleaseArtefactConfigException):
    """Raised when the ``command`` of an artefact is invalid."""


class SEReleaseArtefactConfigInvalidKind(SEInvalidReleaseArtefactConfigException):
    """Raised when the ``kind`` of an artefact is invalid."""


class SEReleaseArtefactConfigInvalidName(SEInvalidReleaseArtefactConfigException):
    """Raised when the ``name`` of an artefact is invalid."""


class SEReleaseArtefactConfigInvalidPath(SEInvalidReleaseArtefactConfigException):
    """Raised when a path of an artefact is invalid."""


class SEReleaseArtefactConfigInvalidPaths(SEInvalidReleaseArtefactConfigException):
    """Raised when a list of paths of an artefact is invalid."""


class SEReleaseArtefactConfigInvalidText(SEInvalidReleaseArtefactConfigException):
    """Raised when a text setting of an artefact is invalid."""


class SEReleaseArtefactConfigKindMismatch(SEInvalidReleaseArtefactConfigException):
    """Raised when the settings of an artefact do not match its kind."""
