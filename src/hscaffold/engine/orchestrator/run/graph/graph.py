from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional

# First-party imports
from hscaffold.engine.orchestrator.run.graph.exception import (
    SEGraphAgentUnknown,
    SEGraphCycle,
    SEGraphDependencyUnknown,
    SEGraphEmpty,
    SEGraphFileShared,
    SEGraphTaskDuplicated,
    SEGraphTestsMissing,
)
from hscaffold.model.engine.orchestrator.run.graph.enums import AgentRole
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask


class TaskGraph:
    """A plan's task graph, validated and split into waves (REQ-T06-01, BR-F5-02, BR-F5-03).

    Attributes:
        tasks (List[PlanTask]): The tasks, in plan order.
        agent_roles (Dict[str, AgentRole]): The project's agent kinds, each with its role.
        logger (Logger): The logger of the class.

    Notes:
        - Only the dependencies decide the waves: two tasks of one wave owning one file are refused, never moved.
    """

    def __init__(
        self,
        tasks: List[PlanTask],
        agent_roles: Dict[str, AgentRole],
        logger: Optional[Logger] = None,
    ) -> None:
        """Create one task graph.

        Args:
            tasks (List[PlanTask]): The tasks, in plan order.
            agent_roles (Dict[str, AgentRole]): The project's agent kinds, each with its role.
            logger (Optional[Logger]): The logger of the class.
        """
        self.tasks: List[PlanTask] = list(tasks)
        self.agent_roles: Dict[str, AgentRole] = dict(agent_roles)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reachable(self, start: PlanTask, by_id: Dict[str, PlanTask]) -> List[str]:
        """List the ids reachable from a task through one dependency or more.

        Args:
            start (PlanTask): The task to start from.
            by_id (Dict[str, PlanTask]): The tasks by id.

        Returns:
            List[str]: The ids reached, in discovery order.
        """
        self.logger.debug("Walking the dependencies of %s.", start.id)
        seen: List[str] = []
        pending: List[str] = list(start.depends_on)
        while pending:
            current = pending.pop()
            if current in seen:
                continue
            seen.append(current)
            pending.extend(by_id[current].depends_on)
        return seen

    def _levels(self) -> Dict[str, int]:
        """Compute the wave level of each task, 1-based.

        Returns:
            Dict[str, int]: The level by task id.

        Notes:
            - The graph must be free of cycles and unknown dependencies.
        """
        self.logger.debug("Computing the wave level of each task.")
        levels: Dict[str, int] = {task.id: 1 for task in self.tasks}
        for _ in self.tasks:
            changed = False
            for task in self.tasks:
                if task.depends_on:
                    level = 1 + max(levels[dependency] for dependency in task.depends_on)
                    if level != levels[task.id]:
                        levels[task.id] = level
                        changed = True
            if not changed:
                break
        return levels

    def _grouped(self) -> List[List[PlanTask]]:
        """Group the tasks by level, each wave in plan order.

        Returns:
            List[List[PlanTask]]: The waves, index 0 being wave 1.
        """
        self.logger.debug("Grouping the tasks by wave.")
        levels = self._levels()
        count = max(levels.values()) if levels else 0
        return [[task for task in self.tasks if levels[task.id] == number] for number in range(1, count + 1)]

    def _check_basics(self) -> None:
        """Run checks 1 to 4: empty, duplicated ids, unknown agents and unknown dependencies.

        Raises:
            SEGraphEmpty: When there is no task.
            SEGraphTaskDuplicated: When two tasks share an id.
            SEGraphAgentUnknown: When a task names an agent that does not exist.
            SEGraphDependencyUnknown: When a task depends on an id no task has.
        """
        self.logger.debug("Checking that the graph has tasks.")
        if not self.tasks:
            cause = "The plan has no task."
            self.logger.error("Refused the task graph: %s", cause)
            raise SEGraphEmpty(cause, "Add at least one task to the plan.")
        self.logger.debug("Checking that the task ids are distinct.")
        ids = [task.id for task in self.tasks]
        for index, task_id in enumerate(ids):
            if task_id in ids[:index]:
                cause = f"The id {task_id} is used by two tasks, in the field id."
                self.logger.error("Refused the task graph: %s", cause)
                raise SEGraphTaskDuplicated(cause, "Give each task its own id.", [task_id], "id")
        self.logger.debug("Checking that every agent exists.")
        unknown_agents = [task.id for task in self.tasks if task.agent not in self.agent_roles]
        if unknown_agents:
            cause = f"The tasks {', '.join(unknown_agents)} name an unknown agent, in the field agent."
            self.logger.error("Refused the task graph: %s", cause)
            raise SEGraphAgentUnknown(cause, "Use an agent kind the project defines.", unknown_agents, "agent")
        self.logger.debug("Checking that every dependency exists.")
        unknown_dependencies = [task.id for task in self.tasks if any(dep not in ids for dep in task.depends_on)]
        if unknown_dependencies:
            missing: List[str] = []
            for task in self.tasks:
                missing.extend(dep for dep in task.depends_on if dep not in ids and dep not in missing)
            cause = (
                f"The tasks {', '.join(unknown_dependencies)} depend on unknown ids {', '.join(missing)}, "
                "in the field depends-on."
            )
            self.logger.error("Refused the task graph: %s", cause)
            raise SEGraphDependencyUnknown(cause, "Depend only on ids of the plan.", unknown_dependencies, "depends-on")

    def _check_cycles(self) -> None:
        """Run check 5: the dependencies hold no cycle.

        Raises:
            SEGraphCycle: When some tasks lie on a cycle.
        """
        self.logger.debug("Checking that the dependencies hold no cycle.")
        by_id = {task.id: task for task in self.tasks}
        on_cycle = [task.id for task in self.tasks if task.id in self._reachable(task, by_id)]
        if on_cycle:
            cause = f"The tasks {', '.join(on_cycle)} lie on a dependency cycle, in the field depends-on."
            self.logger.error("Refused the task graph: %s", cause)
            raise SEGraphCycle(cause, "Break the cycle by removing a dependency.", on_cycle, "depends-on")

    def _check_files(self) -> None:
        """Run check 6: no file is listed by two tasks of one wave.

        Raises:
            SEGraphFileShared: When two tasks of one wave list the same file.
        """
        self.logger.debug("Checking that no file is shared inside a wave.")
        for number, wave in enumerate(self._grouped(), start=1):
            owners: Dict[str, List[str]] = {}
            for task in wave:
                for path in task.files:
                    owners.setdefault(path, []).append(task.id)
            for path in sorted(owners):
                if len(owners[path]) > 1:
                    cause = (
                        f"The tasks {', '.join(owners[path])} of wave {number} "
                        f"all list the file {path}, in the field files."
                    )
                    self.logger.error("Refused the task graph: %s", cause)
                    raise SEGraphFileShared(
                        cause, "Give the file to one task or make one depend on the other.", owners[path], "files"
                    )

    def _check_tests_first(self) -> None:
        """Run check 7: each code task depends directly on a tests task.

        Raises:
            SEGraphTestsMissing: When a code task has no tests task among its dependencies.
        """
        self.logger.debug("Checking that tests come first.")
        by_id = {task.id: task for task in self.tasks}
        missing: List[str] = []
        for task in self.tasks:
            if self.agent_roles[task.agent] != AgentRole.CODE:
                continue
            roles = [self.agent_roles[by_id[dep].agent] for dep in task.depends_on]
            if AgentRole.TESTS not in roles:
                missing.append(task.id)
        if missing:
            cause = (
                f"The code tasks {', '.join(missing)} have no tests task among their dependencies, "
                "in the field depends-on."
            )
            self.logger.error("Refused the task graph: %s", cause)
            raise SEGraphTestsMissing(cause, "Make each code task depend on a tests task.", missing, "depends-on")

    ############################
    # Publicly Exposed Methods #
    ############################

    def validate(self) -> None:
        """Validate the graph, raising the first check that fails.

        Raises:
            SEGraphError: As the first failing check does, one of its seven subclasses.
        """
        self._check_basics()
        self._check_cycles()
        self._check_files()
        self._check_tests_first()
        self.logger.info("The task graph of %d tasks is valid.", len(self.tasks))

    def waves(self) -> List[List[PlanTask]]:
        """Split the tasks into waves, after validating the graph.

        Returns:
            List[List[PlanTask]]: The waves, index 0 being wave 1, each in plan order.

        Raises:
            SEGraphError: As ``validate`` does.
        """
        self.validate()
        waves = self._grouped()
        self.logger.info("Split %d tasks into %d waves.", len(self.tasks), len(waves))
        return waves

    def uncovered(self, requirements: List[str]) -> List[str]:
        """List the requirements that no task lists in ``covers``.

        Args:
            requirements (List[str]): The requirement ids of the ticket.

        Returns:
            List[str]: The ids no task covers, once each, in the order given.

        Notes:
            - The comparison is exact, and the graph is not validated.
        """
        covered = {item for task in self.tasks for item in task.covers}
        missing: List[str] = []
        for requirement in requirements:
            if requirement not in covered and requirement not in missing:
                missing.append(requirement)
        self.logger.debug("Found %d uncovered requirements of %d.", len(missing), len(requirements))
        return missing
