from __future__ import annotations

# Standard library imports
import copy
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.plans.order.task_order import TaskOrder


class AnswerWaves:
    """The waves of a planner's task graph, computed by the engine (UC-F5-02, D47).

    Attributes:
        INTERFACE_LEAD (str): The text that introduces a pinned interface in a task's brief.
        order (TaskOrder): The order of the task IDs, ``K99`` before ``K100``.
        logger (Logger): Logger instance.

    Notes:
        - It is a port of ``computeWaves`` and of the interface folding of ``shapeOf`` of ``ticket-plan.js``.
        - **A task never moves to a wave where another task owns one of its files**, so a wave's hand-offs never clash.
    """

    INTERFACE_LEAD: ClassVar[str] = "\n\nInterface (the tests and the code meet on it): "

    def __init__(self, order: Optional[TaskOrder] = None, logger: Optional[Logger] = None) -> None:
        """Create the computation of the waves.

        Args:
            order (Optional[TaskOrder]): The order of the task IDs. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.order = order if order else TaskOrder()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fold_interface(self, task: JsonTypes.Object) -> None:
        """Trim a task's interface and append it to its brief when the brief lacks it.

        Args:
            task (JsonTypes.Object): The task copy, changed in place.
        """
        interface = str(task.get("interface") or "").strip()
        task["interface"] = interface
        brief = str(task.get("brief") or "")
        if interface and interface not in brief:
            task["brief"] = brief + self.INTERFACE_LEAD + interface
            self.logger.debug("%s: interface appended to the brief", task.get("id"))

    def _dependencies(self, task: JsonTypes.Object) -> List[str]:
        """Read the dependencies of a task.

        Args:
            task (JsonTypes.Object): The task.

        Returns:
            List[str]: Its ``depends_on`` IDs.
        """
        return [str(dependency) for dependency in task.get("depends_on") or []]

    def _files(self, task: JsonTypes.Object) -> List[str]:
        """Read the files of a task.

        Args:
            task (JsonTypes.Object): The task.

        Returns:
            List[str]: Its ``files``.
        """
        return [str(name) for name in task.get("files") or []]

    def _drop_unknown(self, tasks: List[JsonTypes.Object]) -> None:
        """Remove from each task the dependencies that are unknown or itself.

        Args:
            tasks (List[JsonTypes.Object]): The task copies, changed in place.
        """
        known_ids = {str(task["id"]) for task in tasks}
        for task in tasks:
            before = self._dependencies(task)
            kept = [dependency for dependency in before if dependency in known_ids and dependency != task["id"]]
            if len(kept) != len(before):
                self.logger.warning("%s: unknown dependencies dropped", task["id"])
            task["depends_on"] = kept

    def _level(
        self,
        task_id: str,
        by_id: Dict[str, JsonTypes.Object],
        wave: Dict[str, int],
        visiting: Set[str],
    ) -> int:
        """Compute the first wave of a task, one after its latest dependency.

        Args:
            task_id (str): The task's ID.
            by_id (Dict[str, JsonTypes.Object]): Every task by ID.
            wave (Dict[str, int]): The waves already computed, filled in.
            visiting (Set[str]): The tasks being computed, to find a cycle.

        Returns:
            int: The task's wave.

        Raises:
            SEPlanError: When the dependencies loop back to the task.
        """
        if task_id in wave:
            return wave[task_id]
        if task_id in visiting:
            self.logger.error("Dependency cycle through %s.", task_id)
            raise SEPlanError(f"Dependency cycle through {task_id}.")
        visiting.add(task_id)
        levels = [self._level(dependency, by_id, wave, visiting) for dependency in self._dependencies(by_id[task_id])]
        wave[task_id] = 1 + max([0, *levels])
        visiting.discard(task_id)
        return wave[task_id]

    def _settle(self, tasks: List[JsonTypes.Object], wave: Dict[str, int]) -> bool:
        """Walk the tasks once, moving those that precede a dependency or share a file with another of their wave.

        Args:
            tasks (List[JsonTypes.Object]): The task copies.
            wave (Dict[str, int]): The waves, changed in place.

        Returns:
            bool: ``True`` when a task moved.
        """
        changed = False
        owners: Dict[Tuple[int, str], str] = {}
        for task in sorted(tasks, key=lambda item: (wave[str(item["id"])], self.order.key(str(item["id"])))):
            task_id = str(task["id"])
            for dependency in self._dependencies(task):
                if wave[task_id] <= wave[dependency]:
                    wave[task_id] = wave[dependency] + 1
                    changed = True
            files = self._files(task)
            clash = next((name for name in files if owners.get((wave[task_id], name), task_id) != task_id), None)
            if clash is not None:
                other = owners[(wave[task_id], clash)]
                self.logger.info("%s shares %s with %s: moved to wave %d", task_id, clash, other, wave[task_id] + 1)
                wave[task_id] += 1
                return True
            for name in files:
                owners[(wave[task_id], name)] = task_id
        return changed

    ############################
    # Publicly Exposed Methods #
    ############################

    def graph(self, tasks: List[JsonTypes.Object]) -> List[JsonTypes.Object]:
        """Fold the interfaces into the briefs and compute the wave of every task.

        Args:
            tasks (List[JsonTypes.Object]): The planner's tasks, left unchanged.

        Returns:
            List[JsonTypes.Object]: Copies of the tasks, each with its ``wave`` last, sorted by wave then ID,
                ``K99`` before ``K100``.

        Raises:
            SEPlanError: When the dependencies hold a cycle.
        """
        copies: List[JsonTypes.Object] = [copy.deepcopy(task) for task in tasks]
        for task in copies:
            self._fold_interface(task)
        self._drop_unknown(copies)
        by_id = {str(task["id"]): task for task in copies}
        wave: Dict[str, int] = {}
        for task in copies:
            self._level(str(task["id"]), by_id, wave, set())
        while self._settle(copies, wave):
            self.logger.debug("Waves moved: another round")
        result: List[JsonTypes.Object] = [{**task, "wave": wave[str(task["id"])]} for task in copies]
        result.sort(key=lambda item: (int(str(item["wave"])), self.order.key(str(item["id"]))))
        self.logger.info("Computed the waves of %d tasks", len(result))
        return result

    def widths(self, graph: List[JsonTypes.Object]) -> Tuple[int, int]:
        """Measure a graph: its number of waves and the size of its widest wave.

        Args:
            graph (List[JsonTypes.Object]): The tasks, each with its ``wave``.

        Returns:
            Tuple[int, int]: The highest wave and the number of tasks of the widest wave, ``(0, 0)`` when empty.
        """
        counts: Dict[int, int] = {}
        for task in graph:
            number = int(str(task["wave"]))
            counts[number] = counts.get(number, 0) + 1
        if not counts:
            return (0, 0)
        return (max(counts), max(counts.values()))
