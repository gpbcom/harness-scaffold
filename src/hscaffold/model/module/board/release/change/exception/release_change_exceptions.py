from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidReleaseChangeException(SEInvalidModelException):
    """Exception raised when an invalid ReleaseChange is provided."""


class SEReleaseChangeInvalidBranch(SEInvalidReleaseChangeException):
    """Exception raised when an invalid ``branch`` is provided."""


class SEReleaseChangeInvalidKind(SEInvalidReleaseChangeException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEReleaseChangeInvalidNumber(SEInvalidReleaseChangeException):
    """Exception raised when an invalid ``number`` is provided."""


class SEReleaseChangeInvalidTitle(SEInvalidReleaseChangeException):
    """Exception raised when an invalid ``title`` is provided."""
