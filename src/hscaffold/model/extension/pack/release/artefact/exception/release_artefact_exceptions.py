from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReleaseArtefactException(SEInvalidModelException):
    """Exception raised when an invalid ReleaseArtefact is provided."""


class SEReleaseArtefactInvalidBuild(SEInvalidReleaseArtefactException):
    """Exception raised when an invalid ``build`` is provided."""


class SEReleaseArtefactInvalidCredentialKey(SEInvalidReleaseArtefactException):
    """Exception raised when an invalid ``credential_key`` is provided."""


class SEReleaseArtefactInvalidFiles(SEInvalidReleaseArtefactException):
    """Exception raised when invalid ``files`` are provided."""


class SEReleaseArtefactInvalidKind(SEInvalidReleaseArtefactException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEReleaseArtefactInvalidName(SEInvalidReleaseArtefactException):
    """Exception raised when an invalid ``name`` is provided."""


class SEReleaseArtefactInvalidPublish(SEInvalidReleaseArtefactException):
    """Exception raised when an invalid ``publish`` is provided."""


class SEReleaseArtefactInvalidPublishTo(SEInvalidReleaseArtefactException):
    """Exception raised when an invalid ``publish_to`` is provided."""


class SEReleaseArtefactInvalidWorkingFolder(SEInvalidReleaseArtefactException):
    """Exception raised when an invalid ``working_folder`` is provided."""
