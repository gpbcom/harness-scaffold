from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Mapping, Optional, Sequence

# First-party imports
from hscaffold.engine.orchestrator.worktree.ownership.ownership import FileOwnership
from hscaffold.model.engine.orchestrator.fix.claim.claim import BlockerClaim
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


class ClaimTarget:
    """The one test target a claim maps to (BR-F5-15).

    Attributes:
        TESTS_AGENT (ClassVar[str]): The agent kind that writes the tests.
        tasks (List[PlanTask]): The tasks of the plan, in plan order.
        ownership (FileOwnership): The one reading of the files of the tasks.
        logger (Logger): The logger of the class.

    Notes:
        - **A target is never a folder, a glob or a whole suite.**
    """

    TESTS_AGENT: ClassVar[str] = "test-writer"

    def __init__(
        self,
        tasks: Sequence[PlanTask],
        ownership: Optional[Mapping[str, Sequence[str]]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the targets of a plan.

        Args:
            tasks (Sequence[PlanTask]): The tasks of the plan, in plan order.
            ownership (Optional[Mapping[str, Sequence[str]]]): The files of each task id, those of each task when
                ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.tasks: List[PlanTask] = list(tasks)
        entries = ownership if ownership is not None else {task.id: list(task.files) for task in self.tasks}
        self.ownership = FileOwnership(entries)

    ############################
    # Internal Helpers Methods #
    ############################

    def _test_of(self, task_id: Optional[str]) -> Optional[str]:
        """Find the first test file of the test-writer tasks a task depends on directly.

        Args:
            task_id (Optional[str]): The id of the task, ``None`` for no task.

        Returns:
            Optional[str]: The first entry, in plan order, that is neither a folder nor a glob, else ``None``.
        """
        needed = next((task.depends_on for task in self.tasks if task.id == task_id), [])
        for writer in self.tasks:
            if writer.id not in needed or writer.agent != self.TESTS_AGENT:
                continue
            for entry in writer.files:
                if entry.endswith("/"):
                    continue
                for path in self.ownership.expand(entry):
                    if not any(char in path for char in self.ownership.GLOB_CHARS):
                        self.logger.debug("The test of task %s is %s.", task_id, path)
                        return path
        self.logger.debug("Task %s depends on no test file.", task_id)
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_test(self, path: str) -> bool:
        """Tell whether a test-writer task owns a path.

        Args:
            path (str): The relative POSIX path.

        Returns:
            bool: True when a test-writer task owns it.
        """
        owned = any(self.ownership.owns(task.id, path) for task in self.tasks if task.agent == self.TESTS_AGENT)
        self.logger.debug("Path %s is a test: %s.", path, owned)
        return owned

    def target(self, claim: BlockerClaim) -> Optional[str]:
        """Map a claim to its one test target.

        Args:
            claim (BlockerClaim): The claim.

        Returns:
            Optional[str]: The named check, else the claimed test file, else a test of the owner of the file, then of
                the claiming task, else ``None``.
        """
        if claim.check:
            found: Optional[str] = claim.check
        elif self.is_test(claim.file):
            found = claim.file
        else:
            found = self._test_of(self.ownership.owner(claim.file)) or self._test_of(claim.task)
        self.logger.info("The claim of %s on %s has the target %s.", claim.task, claim.file, found)
        return found
