from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidBoardLinkException(SEInvalidModelException):
    """Exception raised when an invalid BoardLink is provided."""


class SEBoardLinkCellMismatch(SEInvalidBoardLinkException):
    """Exception raised when the ``cell`` does not match the pull request or the branch."""


class SEBoardLinkInvalidBranch(SEInvalidBoardLinkException):
    """Exception raised when an invalid ``branch`` is provided."""


class SEBoardLinkInvalidCell(SEInvalidBoardLinkException):
    """Exception raised when an invalid ``cell`` is provided."""


class SEBoardLinkInvalidChecksFailed(SEInvalidBoardLinkException):
    """Exception raised when an invalid ``checks_failed`` is provided."""


class SEBoardLinkInvalidPullRequest(SEInvalidBoardLinkException):
    """Exception raised when an invalid ``pull_request`` is provided."""


class SEBoardLinkInvalidWorktree(SEInvalidBoardLinkException):
    """Exception raised when an invalid ``worktree`` is provided."""
