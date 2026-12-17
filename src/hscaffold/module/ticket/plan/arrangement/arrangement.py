from __future__ import annotations

# Standard library imports
from itertools import pairwise
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphFileShared
from hscaffold.engine.orchestrator.run.graph.graph import TaskGraph
from hscaffold.model.engine.orchestrator.run.graph.enums import AgentRole
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


class PlanArrangement:
    """The waves of a plan, and the dependencies added so that no two tasks of one wave own one file (UC-F5-02).

    Attributes:
        AGENT_ROLES (ClassVar[Dict[str, AgentRole]]): The only agents a plan may use, each with its role.
        logger (Logger): The logger of the class.

    Notes:
        - Two tasks of one wave have no path between them, so that making one depend on the other adds no cycle.
        - Every refusal of the task graph but a shared file goes through.
    """

    AGENT_ROLES: ClassVar[Dict[str, AgentRole]] = {
        "doc-writer": AgentRole.OTHER,
        "frontend-implementer": AgentRole.CODE,
        "implementer": AgentRole.CODE,
        "test-writer": AgentRole.TESTS,
    }

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the arrangement.

        Args:
            logger (Optional[Logger]): The logger of the class.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _shared_file(self, first: PlanTask, second: PlanTask) -> str:
        """Return the first file two tasks both own.

        Args:
            first (PlanTask): The earlier task.
            second (PlanTask): The later task.

        Returns:
            str: The first file of the later task that the earlier one also lists.
        """
        self.logger.debug("Looking for a file shared by %s and %s.", first.id, second.id)
        return next(path for path in second.files if path in first.files)

    ############################
    # Publicly Exposed Methods #
    ############################

    def waves(self, tasks: List[PlanTask]) -> List[List[PlanTask]]:
        """Split the tasks into waves.

        Args:
            tasks (List[PlanTask]): The tasks, in plan order.

        Returns:
            List[List[PlanTask]]: The waves, each in plan order.

        Raises:
            SEGraphError: As the task graph refuses the tasks.
        """
        return TaskGraph(tasks, self.AGENT_ROLES).waves()

    def arrange(self, tasks: List[PlanTask]) -> Tuple[List[PlanTask], List[str]]:
        """Make a task that shares a file with an earlier task of its wave depend on that task.

        Args:
            tasks (List[PlanTask]): The tasks, in plan order.

        Returns:
            Tuple[List[PlanTask], List[str]]: The tasks in plan order and one sentence per move.

        Raises:
            SEGraphError: As the task graph refuses the tasks, but for a shared file.
        """
        arranged: List[PlanTask] = list(tasks)
        moves: List[str] = []
        while True:
            try:
                TaskGraph(arranged, self.AGENT_ROLES).validate()
            except SEGraphFileShared as error:
                by_id = {task.id: task for task in arranged}
                owners = [by_id[task_id] for task_id in error.task_ids]
                for first, second in pairwise(owners):
                    path = self._shared_file(first, second)
                    index = arranged.index(by_id[second.id])
                    arranged[index] = second.model_copy(update={"depends_on": [*second.depends_on, first.id]})
                    move = f"{second.id} moved to a later wave: it shares {path} with {first.id}."
                    self.logger.info("%s", move)
                    moves.append(move)
                continue
            return arranged, moves
