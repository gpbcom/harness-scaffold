from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReleaseRowException(SEInvalidModelException):
    """Exception raised when an invalid ReleaseRow is provided."""


class SEReleaseRowInvalidArtefacts(SEInvalidReleaseRowException):
    """Exception raised when an invalid ``artefacts`` is provided."""


class SEReleaseRowInvalidLine(SEInvalidReleaseRowException):
    """Exception raised when an invalid ``line`` is provided."""


class SEReleaseRowInvalidName(SEInvalidReleaseRowException):
    """Exception raised when an invalid ``name`` is provided."""


class SEReleaseRowInvalidReachedWhen(SEInvalidReleaseRowException):
    """Exception raised when an invalid ``reached_when`` is provided."""


class SEReleaseRowInvalidVersion(SEInvalidReleaseRowException):
    """Exception raised when an invalid ``version`` is provided."""
