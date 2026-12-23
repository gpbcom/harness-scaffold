from __future__ import annotations

# Standard library imports
import hashlib
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Iterable, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.plans.order.task_order import TaskOrder
from bootstrap_harness.plans.rendering.plan_reader import PlanReader


class TaskDefinitions:
    """What each task of a ``PLAN.md`` was asked to do when it was integrated, to see what changed since (TKT-11).

    Attributes:
        KEY (str): The key of the state that holds the fingerprint of each integrated task's definition.
        FIELDS (Tuple[str, ...]): The fields of a task that define its work.
        FILES (str): The field whose order and repeats mean nothing.
        reader (PlanReader): Reads the task graph.
        order (TaskOrder): The order of the task IDs, ``K99`` before ``K100``.
        logger (Logger): Logger instance.

    Notes:
        - A task integrated before its definition was recorded, a task no longer in the plan, and every task of a plan
          that cannot be read count as unchanged.
    """

    KEY: ClassVar[str] = "definitions"
    FIELDS: ClassVar[Tuple[str, ...]] = ("files", "brief", "done_when", "interface")
    FILES: ClassVar[str] = "files"

    def __init__(
        self, reader: Optional[PlanReader] = None, order: Optional[TaskOrder] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the definitions.

        Args:
            reader (Optional[PlanReader]): Reads the task graph. Defaults to a new one.
            order (Optional[TaskOrder]): The order of the task IDs. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.reader = reader if reader else PlanReader()
        self.order = order if order else TaskOrder()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fingerprint(self, task: JsonTypes.Object) -> str:
        """Return the fingerprint of a task's definition.

        Args:
            task (JsonTypes.Object): The task, as the plan holds it.

        Returns:
            str: The SHA-256 of its defining fields.
        """
        defined: Dict[str, JsonTypes.Value] = {key: task.get(key) for key in self.FIELDS}
        files = defined[self.FILES]
        if isinstance(files, list):
            defined[self.FILES] = list(sorted({str(name) for name in files}))
        return hashlib.sha256(json.dumps(defined, sort_keys=True).encode("utf-8")).hexdigest()

    def _fingerprints(self, plan: Path) -> Dict[str, str]:
        """Return the fingerprint of every task of a plan.

        Args:
            plan (Path): The ``PLAN.md``.

        Returns:
            Dict[str, str]: Each task ID with its fingerprint, none when the plan is missing or cannot be read.
        """
        if not plan.is_file():
            self.logger.debug("No plan at %s.", plan)
            return {}
        try:
            graph = self.reader.read_graph(plan.read_text(encoding="utf-8"))[1]
        except SEPlanError as error:
            self.logger.warning("The plan %s cannot be read (%s): no task counts as changed.", plan, error)
            return {}
        return {str(task.get("id")): self._fingerprint(task) for task in graph}

    def _recorded(self, state: JsonTypes.Object) -> Dict[str, str]:
        """Return the fingerprints the state holds.

        Args:
            state (JsonTypes.Object): The ticket's state.

        Returns:
            Dict[str, str]: Each task ID with its recorded fingerprint.
        """
        held = state.get(self.KEY)
        self.logger.debug("Reading the recorded definitions.")
        return {str(task): str(value) for task, value in held.items()} if isinstance(held, dict) else {}

    ############################
    # Publicly Exposed Methods #
    ############################

    def recorded(self, state: JsonTypes.Object) -> List[str]:
        """Return the tasks whose definition the state holds.

        Args:
            state (JsonTypes.Object): The ticket's state.

        Returns:
            List[str]: The task IDs.
        """
        return list(self._recorded(state))

    def changed(self, plan: Path, state: JsonTypes.Object) -> List[str]:
        """Return the tasks whose definition in the plan is not the one recorded at their integration.

        Args:
            plan (Path): The ``PLAN.md``.
            state (JsonTypes.Object): The ticket's state.

        Returns:
            List[str]: The task IDs, sorted.
        """
        recorded = self._recorded(state)
        if not recorded:
            return []
        current = self._fingerprints(plan)
        found = sorted(
            (task for task, value in recorded.items() if task in current and current[task] != value), key=self.order.key
        )
        self.logger.debug("%d tasks changed since their integration.", len(found))
        return found

    def record(self, plan: Path, state: JsonTypes.Object, tasks: Iterable[str]) -> None:
        """Record in the state the definition each task has in the plan now.

        Args:
            plan (Path): The ``PLAN.md``.
            state (JsonTypes.Object): The ticket's state, changed in place.
            tasks (Iterable[str]): The task IDs; one the plan does not hold, such as a fix task, is left out.
        """
        current = self._fingerprints(plan)
        found = {task: current[task] for task in tasks if task in current}
        if found:
            state[self.KEY] = {**self._recorded(state), **found}
            self.logger.debug("Recorded the definition of %d tasks.", len(found))
