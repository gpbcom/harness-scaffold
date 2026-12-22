from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScreenshotManifestException(SEInvalidModelException):
    """Exception raised when an invalid ScreenshotManifest is provided."""


class SEScreenshotManifestInvalidEntries(SEInvalidScreenshotManifestException):
    """Exception raised when an invalid ``entries`` is provided."""


class SEScreenshotManifestInvalidVersion(SEInvalidScreenshotManifestException):
    """Exception raised when an invalid ``version`` is provided."""
