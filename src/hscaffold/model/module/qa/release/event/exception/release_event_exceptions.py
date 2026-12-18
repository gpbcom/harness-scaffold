from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReleaseEventException(SEInvalidModelException):
    """Exception raised when an invalid ReleaseEvent is provided."""


class SEReleaseEventInvalidBuild(SEInvalidReleaseEventException):
    """Exception raised when an invalid ``build`` is provided."""


class SEReleaseEventInvalidManifest(SEInvalidReleaseEventException):
    """Exception raised when an invalid ``manifest`` is provided."""


class SEReleaseEventInvalidRelease(SEInvalidReleaseEventException):
    """Exception raised when an invalid ``release`` is provided."""


class SEReleaseEventInvalidTarget(SEInvalidReleaseEventException):
    """Exception raised when an invalid ``target`` is provided."""
