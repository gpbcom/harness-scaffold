from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidWorktreeException(SEInvalidModelException):
    """Exception raised when an invalid Worktree is provided."""


class SEWorktreeInvalidBaseTree(SEInvalidWorktreeException):
    """Exception raised when an invalid ``base_tree`` is provided."""


class SEWorktreeInvalidPath(SEInvalidWorktreeException):
    """Exception raised when an invalid ``path`` is provided."""


class SEWorktreeInvalidStartCommit(SEInvalidWorktreeException):
    """Exception raised when an invalid ``start_commit`` is provided."""


class SEWorktreeInvalidTask(SEInvalidWorktreeException):
    """Exception raised when an invalid ``task`` is provided."""


class SEWorktreeInvalidTicket(SEInvalidWorktreeException):
    """Exception raised when an invalid ``ticket`` is provided."""
