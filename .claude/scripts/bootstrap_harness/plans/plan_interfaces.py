from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.plan_graph import PlanGraph


class PlanInterfaces:
    """The check that the tasks creating modules, and the tests written for them, pin one interface (LV-P0-03).

    Attributes:
        INTERFACE_KEY (str): The field of a task that pins its interface.
        MODULE_SUFFIXES (Tuple[str, ...]): The ends of a source module's file name.
        TEST_FILE (re.Pattern[str]): A test file, which creates no module.
        DEFERRAL (re.Pattern[str]): An interface that points to another task's text instead of writing it, such as
            ``Same text as K03`` or ``Same text as K100``.
        ADOPTED_KEY (str): The field of the files ``ticket_tree.py adopt`` gave a task during the run.
        logger (Logger): Logger instance.

    Notes:
        - The tests are written first (TKT-4) against an interface the code does not have yet: unless the plan pins
          it, in both briefs, the tests and the code each guess it, and P0 sent 49 blocking files back for it.
        - **A plan written before the ``interface`` field (no task carries it) is left as it was approved** (TKT-11).
        - **An interface is written in full in every task that pins it.** A worker reads only its own brief
          (``plan.py task``): T1.33's and T1.46's planners wrote ``Same text as K03`` in 24 tasks, whose workers
          would never have seen the 13,800 characters of K03's interface. Naming another task's module beside the
          text stays allowed.
        - **A file ``adopt`` gave a task needs no pinned interface** (TKT-19): the interface keeps tests and code
          meeting before either is written, and an adopted file is given when both already run.
    """

    INTERFACE_KEY: ClassVar[str] = "interface"
    ADOPTED_KEY: ClassVar[str] = "adopted"
    MODULE_SUFFIXES: ClassVar[Tuple[str, ...]] = (".py", ".ts", ".tsx", ".vue")
    TEST_FILE: ClassVar[re.Pattern[str]] = re.compile(r"(^|/)(tests?|e2e)/|(^|/)conftest\.py$|\.(spec|test)\.tsx?$")
    DEFERRAL: ClassVar[re.Pattern[str]] = re.compile(
        r"\b(?:same (?:interface |text )*as|see the interface of) (?:task )?[KT]\d{2,}\b", re.IGNORECASE
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check of the interfaces.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _creates_modules(self, task: JsonTypes.Object) -> List[str]:
        """Return the Python or TypeScript source modules a task changes, its tests left out.

        Args:
            task (JsonTypes.Object): The task.

        Returns:
            List[str]: The paths of the modules.
        """
        files = task.get("files")
        names = [f for f in files if isinstance(f, str)] if isinstance(files, list) else []
        given = task.get(self.ADOPTED_KEY)
        adopted = given if isinstance(given, list) else []
        modules = [
            f for f in names if f.endswith(self.MODULE_SUFFIXES) and not self.TEST_FILE.search(f) and f not in adopted
        ]
        self.logger.debug("Task %s creates %d modules.", task.get("id"), len(modules))
        return modules

    def _defers(self, task: JsonTypes.Object) -> bool:
        """Tell whether a task's interface points to another task's text instead of writing it.

        Args:
            task (JsonTypes.Object): The task.

        Returns:
            bool: ``True`` when the interface holds a deferral such as ``Same text as K03``.
        """
        interface = task.get(self.INTERFACE_KEY)
        defers = isinstance(interface, str) and bool(self.DEFERRAL.search(interface))
        self.logger.debug("Task %s defers its interface: %s.", task.get("id"), defers)
        return defers

    def _pinned(self, task: JsonTypes.Object) -> bool:
        """Tell whether a task pins its interface, and its brief carries it to the worker.

        Args:
            task (JsonTypes.Object): The task.

        Returns:
            bool: ``True`` when the interface is written and its brief holds it.
        """
        interface = task.get(self.INTERFACE_KEY)
        brief = task.get("brief")
        pinned = (
            isinstance(interface, str)
            and bool(interface.strip())
            and isinstance(brief, str)
            and interface.strip() in brief
        )
        self.logger.debug("Task %s pins its interface: %s.", task.get("id"), pinned)
        return pinned

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_interfaces(self, tasks: List[JsonTypes.Object]) -> List[str]:
        """Check that each implementer that creates modules, and each test-writer of its tests, pins its interface.

        Args:
            tasks (List[JsonTypes.Object]): The tasks of the plan.

        Returns:
            List[str]: The problems found.

        Notes:
            Every task's interface is also written in full, never as a pointer to another task's text.
        """
        if not any(self.INTERFACE_KEY in task for task in tasks):
            self.logger.debug("No task carries an interface: the plan predates the field.")
            return []
        by_id = {str(task.get("id")): task for task in tasks}
        problems: List[str] = []
        told: Set[str] = set()
        for task in tasks:
            if self._defers(task):
                self.logger.debug("Task %s defers its interface to another task.", task.get("id"))
                problems.append(
                    f"task {task.get('id')}: its interface points to another task's instead of writing it: copy "
                    f"that text in full into {self.INTERFACE_KEY!r} and the brief, since a worker reads only its own "
                    "brief (LV-P0-03, TKT-3)."
                )
            modules = self._creates_modules(task)
            if task.get("agent") not in PlanGraph.IMPLEMENTERS or not modules:
                continue
            task_id = str(task.get("id"))
            if not self._pinned(task):
                problems.append(
                    f"task {task_id}: {task.get('agent')} creates {', '.join(modules[:3])} but pins no interface: "
                    f"write the module paths, classes, signatures and exceptions in {self.INTERFACE_KEY!r} and in its "
                    "brief (LV-P0-03, TKT-3)."
                )
            deps = task.get("depends_on")
            for dep in deps if isinstance(deps, list) else []:
                writer = by_id.get(str(dep))
                if writer is None or writer.get("agent") != PlanGraph.TEST_AGENT or str(dep) in told:
                    continue
                if self._pinned(writer):
                    continue
                told.add(str(dep))
                problems.append(
                    f"task {dep}: {PlanGraph.TEST_AGENT} writes the tests of {task_id}, which creates modules, but "
                    f"pins no interface: write the interface its tests are written against in {self.INTERFACE_KEY!r} "
                    "and in its brief (LV-P0-03, TKT-3)."
                )
        return problems
