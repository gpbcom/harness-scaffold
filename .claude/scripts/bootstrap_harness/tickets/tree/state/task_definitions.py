from __future__ import annotations

# Standard library imports
import hashlib
import json
import re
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
        MATERIAL_FIELDS (Tuple[str, ...]): The fields of a task that define its work, compared whole.
        SETS (Tuple[str, ...]): The fields whose order and repeats mean nothing.
        BRIEF (str): The field of prose, of which only the code it names counts.
        CODE_SPAN (re.Pattern[str]): A span of code in a brief, between backticks.
        PREFIX (str): The start of a fingerprint of the material fields, which tells it from a legacy one.
        LEGACY_FIELDS (Tuple[str, ...]): The fields a fingerprint recorded before the material fields held, brief
            whole.
        FILES (str): The field of the task's files.
        reader (PlanReader): Reads the task graph.
        order (TaskOrder): The order of the task IDs, ``K99`` before ``K100``.
        logger (Logger): Logger instance.

    Notes:
        - **Only a material change runs a task again** (TKT-11, L-183): its ``agent``, ``files``, ``interface``,
          ``depends_on`` or ``done_when``, or a name of code its ``brief`` writes between backticks (a module, a
          class, a signature, a path, a command). A title, and a brief reworded around the same code, are prose: the
          task stays integrated, and a push the person approved stays approved.
        - **An integrated task with no recorded definition is changed** (L-182): its work answered a plan nobody
          recorded, such as the plan before a re-plan that reused its ID. A fix task, which no plan holds, never is.
        - A fingerprint recorded before the material fields (a bare SHA-256 of ``files``, ``brief``, ``done_when``
          and ``interface``) is compared as it was recorded, then recorded anew at the task's next integration.
        - A task no longer in the plan, and every task of a plan that cannot be read, count as unchanged.
    """

    KEY: ClassVar[str] = "definitions"
    MATERIAL_FIELDS: ClassVar[Tuple[str, ...]] = ("agent", "files", "interface", "depends_on", "done_when")
    SETS: ClassVar[Tuple[str, ...]] = ("files", "depends_on")
    BRIEF: ClassVar[str] = "brief"
    CODE_SPAN: ClassVar[re.Pattern[str]] = re.compile(r"`+([^`]+)`+")
    PREFIX: ClassVar[str] = "material:"
    LEGACY_FIELDS: ClassVar[Tuple[str, ...]] = ("files", "brief", "done_when", "interface")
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

    def _digest(self, defined: Dict[str, JsonTypes.Value]) -> str:
        """Return the SHA-256 of some fields of a task.

        Args:
            defined (Dict[str, JsonTypes.Value]): The fields, by name.

        Returns:
            str: The hexadecimal digest of their JSON, keys sorted.
        """
        return hashlib.sha256(json.dumps(defined, sort_keys=True).encode("utf-8")).hexdigest()

    def _fingerprint(self, task: JsonTypes.Object) -> str:
        """Return the fingerprint of a task's material definition.

        Args:
            task (JsonTypes.Object): The task, as the plan holds it.

        Returns:
            str: ``PREFIX`` and the SHA-256 of its material fields and of the code its brief names.
        """
        defined: Dict[str, JsonTypes.Value] = {key: task.get(key) for key in self.MATERIAL_FIELDS}
        for key in self.SETS:
            values = defined[key]
            if isinstance(values, list):
                defined[key] = list(sorted({str(name) for name in values}))
        brief = task.get(self.BRIEF)
        spans = self.CODE_SPAN.findall(brief) if isinstance(brief, str) else []
        defined[self.BRIEF] = list(sorted({" ".join(span.split()) for span in spans}))
        return self.PREFIX + self._digest(defined)

    def _legacy_fingerprint(self, task: JsonTypes.Object) -> str:
        """Return the fingerprint a task's definition had before the material fields, brief whole.

        Args:
            task (JsonTypes.Object): The task, as the plan holds it.

        Returns:
            str: The SHA-256 of its legacy fields.
        """
        defined: Dict[str, JsonTypes.Value] = {key: task.get(key) for key in self.LEGACY_FIELDS}
        files = defined[self.FILES]
        if isinstance(files, list):
            defined[self.FILES] = list(sorted({str(name) for name in files}))
        return self._digest(defined)

    def _tasks(self, plan: Path) -> Dict[str, JsonTypes.Object]:
        """Return every task of a plan, by ID.

        Args:
            plan (Path): The ``PLAN.md``.

        Returns:
            Dict[str, JsonTypes.Object]: Each task ID with its task, none when the plan is missing or cannot be read.
        """
        if not plan.is_file():
            self.logger.debug("No plan at %s.", plan)
            return {}
        try:
            graph = self.reader.read_graph(plan.read_text(encoding="utf-8"))[1]
        except SEPlanError as error:
            self.logger.warning("The plan %s cannot be read (%s): no task counts as changed.", plan, error)
            return {}
        return {str(task.get("id")): task for task in graph}

    def _differs(self, recorded: Optional[str], task: JsonTypes.Object) -> bool:
        """Return whether a task's definition in the plan is not the one recorded at its integration.

        Args:
            recorded (Optional[str]): The recorded fingerprint, ``None`` when none was recorded.
            task (JsonTypes.Object): The task, as the plan holds it now.

        Returns:
            bool: ``True`` when none was recorded, or when the recorded one differs from the plan's.
        """
        if recorded is None:
            return True
        if recorded.startswith(self.PREFIX):
            return recorded != self._fingerprint(task)
        return recorded != self._legacy_fingerprint(task)

    def _fingerprints(self, plan: Path) -> Dict[str, str]:
        """Return the fingerprint of every task of a plan.

        Args:
            plan (Path): The ``PLAN.md``.

        Returns:
            Dict[str, str]: Each task ID with its fingerprint, none when the plan is missing or cannot be read.
        """
        found = {task: self._fingerprint(entry) for task, entry in self._tasks(plan).items()}
        self.logger.debug("Fingerprinted %d tasks of %s.", len(found), plan)
        return found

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

    def changed(self, plan: Path, state: JsonTypes.Object, integrated: Iterable[str]) -> List[str]:
        """Return the integrated tasks whose definition in the plan is not the one recorded at their integration.

        Args:
            plan (Path): The ``PLAN.md``.
            state (JsonTypes.Object): The ticket's state.
            integrated (Iterable[str]): The integrated task IDs.

        Returns:
            List[str]: The task IDs, sorted: those whose material definition changed, and those the plan holds with
            no recorded definition.
        """
        tasks = self._tasks(plan)
        recorded = self._recorded(state)
        found = sorted(
            {task for task in integrated if task in tasks and self._differs(recorded.get(task), tasks[task])},
            key=self.order.key,
        )
        unrecorded = [task for task in found if task not in recorded]
        if unrecorded:
            self.logger.info("Integrated with no recorded definition, so run again: %s.", ", ".join(unrecorded))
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
