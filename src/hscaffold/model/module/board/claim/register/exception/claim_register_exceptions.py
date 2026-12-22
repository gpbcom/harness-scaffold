from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidClaimRegisterException(SEInvalidModelException):
    """Exception raised when an invalid ClaimRegister is provided."""


class SEClaimRegisterDuplicateTicket(SEInvalidClaimRegisterException):
    """Exception raised when two claims share a ticket."""


class SEClaimRegisterInvalidClaims(SEInvalidClaimRegisterException):
    """Exception raised when an invalid ``claims`` is provided."""
