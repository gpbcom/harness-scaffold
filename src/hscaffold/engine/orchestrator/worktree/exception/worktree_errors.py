from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEWorktreeError(SEError):
    """Base class for every error raised while a run handles its worktrees.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed worktree, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEWorktreeActionRefusedError(SEWorktreeError):
    """Raised when an agent attempts a Git action reserved to a person."""


class SEWorktreeGitFailedError(SEWorktreeError):
    """Raised when Git is missing, times out or exits with an error."""
