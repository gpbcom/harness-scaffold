from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidClaimRecordException(SEInvalidModelException):
    """Exception raised when an invalid ClaimRecord is provided."""


class SEClaimRecordActivityBeforeClaim(SEInvalidClaimRecordException):
    """Exception raised when ``last_activity_at`` is before ``claimed_at``."""


class SEClaimRecordInvalidClaimedAt(SEInvalidClaimRecordException):
    """Exception raised when an invalid ``claimed_at`` is provided."""


class SEClaimRecordInvalidHandedOverFrom(SEInvalidClaimRecordException):
    """Exception raised when an invalid ``handed_over_from`` is provided."""


class SEClaimRecordInvalidLastActivityAt(SEInvalidClaimRecordException):
    """Exception raised when an invalid ``last_activity_at`` is provided."""


class SEClaimRecordInvalidPerson(SEInvalidClaimRecordException):
    """Exception raised when an invalid ``person`` is provided."""


class SEClaimRecordInvalidReleaseReason(SEInvalidClaimRecordException):
    """Exception raised when an invalid ``release_reason`` is provided."""


class SEClaimRecordInvalidTicket(SEInvalidClaimRecordException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SEClaimRecordInvalidVerified(SEInvalidClaimRecordException):
    """Exception raised when an invalid ``verified`` is provided."""
