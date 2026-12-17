from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBranchProtectionException(SEInvalidModelException):
    """Exception raised when an invalid BranchProtection is provided."""


class SEBranchProtectionInvalidBranch(SEInvalidBranchProtectionException):
    """Exception raised when an invalid ``branch`` is provided."""


class SEBranchProtectionInvalidForcePushAllowed(SEInvalidBranchProtectionException):
    """Exception raised when an invalid ``force_push_allowed`` is provided."""


class SEBranchProtectionInvalidNotes(SEInvalidBranchProtectionException):
    """Exception raised when an invalid ``notes`` is provided."""


class SEBranchProtectionInvalidRequiredApprovals(SEInvalidBranchProtectionException):
    """Exception raised when an invalid ``required_approvals`` is provided."""


class SEBranchProtectionInvalidRequiredChecks(SEInvalidBranchProtectionException):
    """Exception raised when an invalid ``required_checks`` is provided."""


class SEBranchProtectionInvalidSignedCommits(SEInvalidBranchProtectionException):
    """Exception raised when an invalid ``signed_commits`` is provided."""
