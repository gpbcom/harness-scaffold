from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGitBranchException(SEInvalidModelException):
    """Exception raised when an invalid GitBranch is provided."""


class SEGitBranchInvalidCommit(SEInvalidGitBranchException):
    """Exception raised when an invalid ``commit`` is provided."""


class SEGitBranchInvalidName(SEInvalidGitBranchException):
    """Exception raised when an invalid ``name`` is provided."""
