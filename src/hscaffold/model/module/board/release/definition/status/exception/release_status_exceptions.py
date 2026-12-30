from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReleaseStatusException(SEInvalidModelException):
    """Exception raised when an invalid ReleaseStatus is provided."""


class SEReleaseStatusInvalidDefinition(SEInvalidReleaseStatusException):
    """Exception raised when an invalid ``definition`` is provided."""


class SEReleaseStatusInvalidLeft(SEInvalidReleaseStatusException):
    """Exception raised when an invalid ``left`` is provided."""


class SEReleaseStatusInvalidState(SEInvalidReleaseStatusException):
    """Exception raised when an invalid ``state`` is provided."""


class SEReleaseStatusLeftMismatch(SEInvalidReleaseStatusException):
    """Exception raised when ``left`` lists tickets for a release that is not pending."""
