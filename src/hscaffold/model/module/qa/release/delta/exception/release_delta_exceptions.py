from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReleaseDeltaException(SEInvalidModelException):
    """Exception raised when an invalid ReleaseDelta is provided."""


class SEReleaseDeltaInvalidAdded(SEInvalidReleaseDeltaException):
    """Exception raised when an invalid ``added`` is provided."""


class SEReleaseDeltaInvalidChanged(SEInvalidReleaseDeltaException):
    """Exception raised when an invalid ``changed`` is provided."""


class SEReleaseDeltaInvalidNotYetDelivered(SEInvalidReleaseDeltaException):
    """Exception raised when an invalid ``not-yet-delivered`` is provided."""


class SEReleaseDeltaInvalidPrevious(SEInvalidReleaseDeltaException):
    """Exception raised when an invalid ``previous`` is provided."""


class SEReleaseDeltaInvalidRelease(SEInvalidReleaseDeltaException):
    """Exception raised when an invalid ``release`` is provided."""


class SEReleaseDeltaInvalidUnchanged(SEInvalidReleaseDeltaException):
    """Exception raised when an invalid ``unchanged`` is provided."""


class SEReleaseDeltaOverlap(SEInvalidReleaseDeltaException):
    """Exception raised when a specification ID is in two of the four lists."""
