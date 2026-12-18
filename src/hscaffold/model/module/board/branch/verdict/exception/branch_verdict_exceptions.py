from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBranchVerdictException(SEInvalidModelException):
    """Exception raised when an invalid BranchVerdict is provided."""


class SEBranchVerdictActionMismatch(SEInvalidBranchVerdictException):
    """Exception raised when the ``action`` does not fit the ``verdict``."""


class SEBranchVerdictInvalidAction(SEInvalidBranchVerdictException):
    """Exception raised when an invalid ``action`` is provided."""


class SEBranchVerdictInvalidBase(SEInvalidBranchVerdictException):
    """Exception raised when an invalid ``base`` is provided."""


class SEBranchVerdictInvalidBranch(SEInvalidBranchVerdictException):
    """Exception raised when an invalid ``branch`` is provided."""


class SEBranchVerdictInvalidLocation(SEInvalidBranchVerdictException):
    """Exception raised when an invalid ``location`` is provided."""


class SEBranchVerdictInvalidReason(SEInvalidBranchVerdictException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEBranchVerdictInvalidTicket(SEInvalidBranchVerdictException):
    """Exception raised when an invalid ``ticket`` is provided."""


class SEBranchVerdictInvalidVerdict(SEInvalidBranchVerdictException):
    """Exception raised when an invalid ``verdict`` is provided."""


class SEBranchVerdictInvalidWorktree(SEInvalidBranchVerdictException):
    """Exception raised when an invalid ``worktree`` is provided."""
