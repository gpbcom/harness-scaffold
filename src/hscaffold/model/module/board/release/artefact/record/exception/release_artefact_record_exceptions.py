from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReleaseArtefactRecordException(SEInvalidModelException):
    """Exception raised when an invalid ReleaseArtefactRecord is provided."""


class SEReleaseArtefactRecordInvalidAddress(SEInvalidReleaseArtefactRecordException):
    """Exception raised when an invalid ``address`` is provided."""


class SEReleaseArtefactRecordInvalidFile(SEInvalidReleaseArtefactRecordException):
    """Exception raised when an invalid ``file`` is provided."""


class SEReleaseArtefactRecordInvalidKind(SEInvalidReleaseArtefactRecordException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEReleaseArtefactRecordInvalidName(SEInvalidReleaseArtefactRecordException):
    """Exception raised when an invalid ``name`` is provided."""


class SEReleaseArtefactRecordInvalidPublishTo(SEInvalidReleaseArtefactRecordException):
    """Exception raised when an invalid ``publish_to`` is provided."""


class SEReleaseArtefactRecordInvalidSha256(SEInvalidReleaseArtefactRecordException):
    """Exception raised when an invalid ``sha256`` is provided."""


class SEReleaseArtefactRecordInvalidState(SEInvalidReleaseArtefactRecordException):
    """Exception raised when an invalid ``state`` is provided."""
