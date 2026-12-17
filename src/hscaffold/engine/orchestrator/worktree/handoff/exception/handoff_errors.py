from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEHandoffError(SEError):
    """Base class for every error raised while a worker's hand-off is saved, loaded or removed.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of a failed hand-off, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEHandoffCommittedError(SEHandoffError):
    """Raised when the HEAD of a worktree moved, so an agent committed, merged, rebased or reset."""


class SEHandoffMissingError(SEHandoffError):
    """Raised when no hand-off record exists for a task."""


class SEHandoffUnreadableError(SEHandoffError):
    """Raised when a hand-off record is not valid JSON or not a valid hand-off."""
