from __future__ import annotations

# Standard library imports
from itertools import pairwise
from logging import Logger, getLogger
from pathlib import PurePosixPath
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphFileShared, SEGraphInterfaceMissing
from hscaffold.engine.orchestrator.run.graph.graph import TaskGraph
from hscaffold.model.engine.orchestrator.run.graph.enums import AgentRole
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


class PlanArrangement:
    """The waves of a plan, and the dependencies added so that no two tasks of one wave own one file (UC-F5-02).

    Attributes:
        AGENT_ROLES (ClassVar[Dict[str, AgentRole]]): The only agents a plan may use, each with its role.
        MODULE_SUFFIXES (ClassVar[Tuple[str, ...]]): The suffixes of a module file.
        TEST_FOLDERS (ClassVar[Tuple[str, ...]]): The folders whose files are no module.
        logger (Logger): The logger of the class.

    Notes:
        - Two tasks of one wave have no path between them, so that making one depend on the other adds no cycle.
        - Every refusal of the task graph but a shared file goes through.
        - A tests task pins the interface of the modules it or a code task depending on it writes (UC-F5-02).
    """

    AGENT_ROLES: ClassVar[Dict[str, AgentRole]] = {
        "doc-writer": AgentRole.OTHER,
        "frontend-implementer": AgentRole.CODE,
        "implementer": AgentRole.CODE,
        "test-writer": AgentRole.TESTS,
    }
    MODULE_SUFFIXES: ClassVar[Tuple[str, ...]] = (".js", ".py", ".ts", ".tsx", ".vue")
    TEST_FOLDERS: ClassVar[Tuple[str, ...]] = ("e2e", "test", "tests")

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

    def _is_module(self, path: str) -> bool:
        """Say whether a file is a module: a source file that is no test.

        Args:
            path (str): The file, as the plan writes it.

        Returns:
            bool: Whether the file is a module.
        """
        file = PurePosixPath(path)
        name = file.name
        is_test = (
            name == "conftest.py"
            or name.startswith("test_")
            or name.endswith("_test.py")
            or ".test." in name
            or ".spec." in name
            or any(folder in self.TEST_FOLDERS for folder in file.parts[:-1])
        )
        is_module = file.suffix in self.MODULE_SUFFIXES and not is_test
        self.logger.debug("%s is a module: %s.", path, is_module)
        return is_module

    ############################
    # Publicly Exposed Methods #
    ############################

    def module_files(self, task: PlanTask) -> List[str]:
        """Return the files of a task that are modules.

        Args:
            task (PlanTask): The task.

        Returns:
            List[str]: The module files, in the task's order.
        """
        modules = [path for path in task.files if self._is_module(path)]
        self.logger.debug("Task %s has %d module files.", task.id, len(modules))
        return modules

    def unpinned(self, tasks: List[PlanTask]) -> List[str]:
        """Return the tests tasks that must pin an interface and pin none.

        Args:
            tasks (List[PlanTask]): The tasks, in plan order.

        Returns:
            List[str]: The ids of those tasks, in plan order.

        Notes:
            - A tests task must pin one when it has a module file, or a code task with a module file depends on it
              directly.
        """
        coded = {
            dependency
            for task in tasks
            if self.AGENT_ROLES.get(task.agent) is AgentRole.CODE and self.module_files(task)
            for dependency in task.depends_on
        }
        unpinned = [
            task.id
            for task in tasks
            if self.AGENT_ROLES.get(task.agent) is AgentRole.TESTS
            and not task.interface.strip()
            and (task.id in coded or self.module_files(task))
        ]
        self.logger.debug("%d tests tasks pin no interface.", len(unpinned))
        return unpinned

    def waves(self, tasks: List[PlanTask]) -> List[List[PlanTask]]:
        """Split the tasks into waves.

        Args:
            tasks (List[PlanTask]): The tasks, in plan order.

        Returns:
            List[List[PlanTask]]: The waves, each in plan order.

        Raises:
            SEGraphError: As the task graph refuses the tasks, or as SEGraphInterfaceMissing when a tests task pins no
                interface.
        """
        waves = TaskGraph(tasks, self.AGENT_ROLES).waves()
        unpinned = self.unpinned(tasks)
        if unpinned:
            cause = f"The tests tasks {', '.join(unpinned)} pin nothing in their field interface."
            self.logger.error("%s", cause)
            raise SEGraphInterfaceMissing(
                cause,
                "Pin the module paths, classes, signatures and exceptions in the interface of each tests task.",
                task_ids=unpinned,
                field="interface",
            )
        self.logger.debug("The plan splits into %d waves.", len(waves))
        return waves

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
