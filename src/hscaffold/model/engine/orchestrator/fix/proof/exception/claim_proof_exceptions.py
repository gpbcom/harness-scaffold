from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidClaimProofException(SEInvalidModelException):
    """Exception raised when an invalid ClaimProof is provided."""


class SEClaimProofInvalidClaim(SEInvalidClaimProofException):
    """Exception raised when an invalid ``claim`` is provided."""


class SEClaimProofInvalidOutcome(SEInvalidClaimProofException):
    """Exception raised when an invalid ``outcome`` is provided."""


class SEClaimProofInvalidOutput(SEInvalidClaimProofException):
    """Exception raised when an invalid ``output`` is provided."""


class SEClaimProofInvalidTarget(SEInvalidClaimProofException):
    """Exception raised when an invalid ``target`` is provided."""
