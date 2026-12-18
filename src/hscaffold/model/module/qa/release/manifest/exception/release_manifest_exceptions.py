from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReleaseManifestException(SEInvalidModelException):
    """Exception raised when an invalid ReleaseManifest is provided."""


class SEReleaseManifestInvalidBuild(SEInvalidReleaseManifestException):
    """Exception raised when an invalid ``build`` is provided."""


class SEReleaseManifestInvalidDelivers(SEInvalidReleaseManifestException):
    """Exception raised when an invalid ``delivers`` is provided."""


class SEReleaseManifestInvalidLater(SEInvalidReleaseManifestException):
    """Exception raised when an invalid ``later`` is provided."""


class SEReleaseManifestInvalidRelease(SEInvalidReleaseManifestException):
    """Exception raised when an invalid ``release`` is provided."""


class SEReleaseManifestInvalidSpecChecksum(SEInvalidReleaseManifestException):
    """Exception raised when an invalid ``spec-checksum`` is provided."""


class SEReleaseManifestOverlap(SEInvalidReleaseManifestException):
    """Exception raised when a specification ID is both delivered and later."""


class SEReleaseManifestUnknownSpecId(SEInvalidReleaseManifestException):
    """Exception raised when a specification ID is not one of the known IDs."""
