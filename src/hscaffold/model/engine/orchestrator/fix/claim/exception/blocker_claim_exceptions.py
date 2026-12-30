from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBlockerClaimException(SEInvalidModelException):
    """Exception raised when an invalid BlockerClaim is provided."""


class SEBlockerClaimInvalidChange(SEInvalidBlockerClaimException):
    """Exception raised when an invalid ``change`` is provided."""


class SEBlockerClaimInvalidCheck(SEInvalidBlockerClaimException):
    """Exception raised when an invalid ``check`` is provided."""


class SEBlockerClaimInvalidFile(SEInvalidBlockerClaimException):
    """Exception raised when an invalid ``file`` is provided."""


class SEBlockerClaimInvalidTask(SEInvalidBlockerClaimException):
    """Exception raised when an invalid ``task`` is provided."""
