from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidToolAvailabilityException(SEInvalidModelException):
    """Exception raised when an invalid ToolAvailability is provided."""


class SEToolAvailabilityInconsistent(SEInvalidToolAvailabilityException):
    """Exception raised when a tool that is not installed has a version or headless mode."""


class SEToolAvailabilityInvalidHeadless(SEInvalidToolAvailabilityException):
    """Exception raised when an invalid ``headless`` is provided."""


class SEToolAvailabilityInvalidInstalled(SEInvalidToolAvailabilityException):
    """Exception raised when an invalid ``installed`` is provided."""


class SEToolAvailabilityInvalidVersion(SEInvalidToolAvailabilityException):
    """Exception raised when an invalid ``version`` is provided."""
