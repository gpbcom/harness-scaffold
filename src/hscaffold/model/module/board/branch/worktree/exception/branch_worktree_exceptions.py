from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBranchWorktreeException(SEInvalidModelException):
    """Exception raised when an invalid BranchWorktree is provided."""


class SEBranchWorktreeInvalidBranch(SEInvalidBranchWorktreeException):
    """Exception raised when an invalid ``branch`` is provided."""


class SEBranchWorktreeInvalidPath(SEInvalidBranchWorktreeException):
    """Exception raised when an invalid ``path`` is provided."""
