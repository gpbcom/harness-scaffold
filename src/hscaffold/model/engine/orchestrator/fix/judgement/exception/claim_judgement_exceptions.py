from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidClaimJudgementException(SEInvalidModelException):
    """Exception raised when an invalid ClaimJudgement is provided."""


class SEClaimJudgementInvalidDecision(SEInvalidClaimJudgementException):
    """Exception raised when an invalid ``decision`` is provided."""


class SEClaimJudgementInvalidOwner(SEInvalidClaimJudgementException):
    """Exception raised when an invalid ``owner`` is provided."""


class SEClaimJudgementInvalidProof(SEInvalidClaimJudgementException):
    """Exception raised when an invalid ``proof`` is provided."""


class SEClaimJudgementInvalidReason(SEInvalidClaimJudgementException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEClaimJudgementOwnerMismatch(SEInvalidClaimJudgementException):
    """Exception raised when ``owner`` and ``decision`` do not agree."""
