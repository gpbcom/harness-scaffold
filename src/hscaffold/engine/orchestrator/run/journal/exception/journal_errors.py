from __future__ import annotations

# Standard library imports
from typing import List, Sequence

# First-party imports
from hscaffold.core.exception import SEError


class SEJournalError(SEError):
    """Base class for every error raised while reading, writing or using a run journal."""


class SEJournalMissing(SEJournalError):
    """Raised when a task changes state and no journal exists yet."""


class SEJournalPlanChanged(SEJournalError):
    """Raised when the approved plan differs from the plan the journal records.

    Attributes:
        task_ids (List[str]): The ids of the tasks that changed, were added or were removed.
    """

    def __init__(self, task_ids: Sequence[str], cause: str, action: str) -> None:
        """Create one plan-changed error from the ids of the changed tasks, its cause and its action.

        Args:
            task_ids (Sequence[str]): The ids of the tasks that changed.
            cause (str): One sentence that names every changed task, ending with a full stop.
            action (str): One sentence that says what to do next, ending with a full stop.
        """
        self.task_ids: List[str] = list(task_ids)
        super().__init__(cause, action)


class SEJournalPlanInvalid(SEJournalError):
    """Raised when a plan task has no non-empty string id, or two plan tasks share one id."""


class SEJournalTaskIntegrated(SEJournalError):
    """Raised when a task that is already integrated is started or ended."""


class SEJournalTransitionRefused(SEJournalError):
    """Raised when the state of a task does not allow the transition asked for."""


class SEJournalUnknownTask(SEJournalError):
    """Raised when a task id is not in the journal."""


class SEJournalUnreadable(SEJournalError):
    """Raised when the journal cannot be read, is not valid, or holds another ticket."""


class SEJournalUnwritable(SEJournalError):
    """Raised when the journal or its folder cannot be written."""
