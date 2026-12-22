from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidClaimConflictException(SEInvalidModelException):
    """Exception raised when an invalid ClaimConflict is provided."""


class SEClaimConflictInvalidHolderAccount(SEInvalidClaimConflictException):
    """Exception raised when an invalid ``holder_account`` is provided."""


class SEClaimConflictInvalidHolderName(SEInvalidClaimConflictException):
    """Exception raised when an invalid ``holder_name`` is provided."""


class SEClaimConflictInvalidIdleDays(SEInvalidClaimConflictException):
    """Exception raised when an invalid ``idle_days`` is provided."""


class SEClaimConflictInvalidTicket(SEInvalidClaimConflictException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SEClaimConflictInvalidTitle(SEInvalidClaimConflictException):
    """Exception raised when an invalid ``title`` is provided."""
