from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidClaimCheckResultException(SEInvalidModelException):
    """Exception raised when an invalid ClaimCheckResult is provided."""


class SEClaimCheckResultInvalidOutput(SEInvalidClaimCheckResultException):
    """Exception raised when an invalid ``output`` is provided."""


class SEClaimCheckResultInvalidPassed(SEInvalidClaimCheckResultException):
    """Exception raised when an invalid ``passed`` is provided."""
