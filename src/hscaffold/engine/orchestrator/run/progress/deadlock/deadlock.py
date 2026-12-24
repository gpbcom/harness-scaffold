from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Set

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.partner.partner import TaskPartners


class DeadlockFinder:
    """Find the tasks that block each other.

    Attributes:
        logger (Logger): The logger of the finder.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the finder.

        Args:
            logger (Optional[Logger]): The logger of the finder.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reachable(self, task_id: str, blocked_by: Dict[str, List[str]]) -> Set[str]:
        """Collect the tasks that a task waits on, directly or through other tasks.

        Args:
            task_id (str): The task to start from.
            blocked_by (Dict[str, List[str]]): The blockers of each task.

        Returns:
            Set[str]: The tasks reached.
        """
        reached: Set[str] = set()
        pending = list(blocked_by.get(task_id, []))
        while pending:
            blocker = pending.pop()
            if blocker not in reached:
                reached.add(blocker)
                pending.extend(blocked_by.get(blocker, []))
        self.logger.debug("Task %s waits on %d tasks.", task_id, len(reached))
        return reached

    ############################
    # Publicly Exposed Methods #
    ############################

    def partners(self, blocked_by: Dict[str, List[str]]) -> List[TaskPartners]:
        """Find, for each task on a cycle, the other tasks of its cycles.

        Args:
            blocked_by (Dict[str, List[str]]): The blockers of each task.

        Returns:
            List[TaskPartners]: The partners of each task that lies on a cycle, sorted by task id.

        Notes:
            - Two tasks are partners when each waits on the other, directly or through other tasks, so cycles that
              share a task make one group.
        """
        reach = {task_id: self._reachable(task_id, blocked_by) for task_id in blocked_by}
        found: List[TaskPartners] = []
        for task_id, reached in sorted(reach.items()):
            others = sorted(other for other in reached if other != task_id and task_id in reach.get(other, set()))
            if others:
                found.append(TaskPartners(task_id=task_id, partners=others))
        self.logger.debug("Found %d deadlocked tasks.", len(found))
        return found
