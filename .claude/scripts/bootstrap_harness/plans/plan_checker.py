from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.importer.plan_importers import PlanImporters
from bootstrap_harness.plans.plan_folder_names import PlanFolderNames
from bootstrap_harness.plans.plan_graph import PlanGraph
from bootstrap_harness.plans.plan_interfaces import PlanInterfaces
from bootstrap_harness.plans.plan_shared_files import PlanSharedFiles
from bootstrap_harness.plans.wait.plan_stale_waits import PlanStaleWaits
from bootstrap_harness.tickets.ticket_screens import TicketScreens


class PlanChecker:
    """The check of one ``PLAN.md``: its status line, its json block and the task graph it holds (TKT-3, TKT-21).

    Attributes:
        STATUS_LINES (Tuple[str, ...]): The status lines a plan may have.
        STATUS_PREFIX (str): What starts the status line.
        JSON_BLOCK (re.Pattern[str]): The fenced json block that holds the task graph.
        E2E_FILE (re.Pattern[str]): A file of a front end's Playwright tests.
        graph (PlanGraph): Checks the tasks and their waves.
        folders (PlanFolderNames): Checks the folders of the tasks' files against the ``folder-names`` rule.
        interfaces (PlanInterfaces): Checks the pinned interfaces.
        shared (PlanSharedFiles): Checks the owners of the shared files: READMEs, graphs and lock files.
        importers (PlanImporters): Checks the owners of the files that import a changed name.
        waits (PlanStaleWaits): Checks that no brief waits for a ticket already done.
        screens (TicketScreens): Reads the screens of the plan's ticket.
        logger (Logger): Logger instance.

    Notes:
        - The json block is the only source of the task graph (TKT-3): a plan with none, with several, or with one
          that does not parse is refused before the graph is read.
        - The ticket and the repository root are read from the plan's path, ``<root>/docs/tickets/<ID>/PLAN.md``.
    """

    STATUS_LINES: ClassVar[Tuple[str, ...]] = ("**Plan:** 🟡 Awaiting approval", "**Plan:** 🟢 Approved")
    STATUS_PREFIX: ClassVar[str] = "**Plan:**"
    JSON_BLOCK: ClassVar[re.Pattern[str]] = re.compile(r"^```json[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
    E2E_FILE: ClassVar[re.Pattern[str]] = re.compile(r"^frontend/(?:[^/]+/)+e2e/")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check of the plans.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.graph = PlanGraph()
        self.folders = PlanFolderNames()
        self.interfaces = PlanInterfaces()
        self.shared = PlanSharedFiles()
        self.importers = PlanImporters()
        self.waits = PlanStaleWaits()
        self.screens = TicketScreens()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_screens(self, path: Path, tasks: List[JsonTypes.Object]) -> List[str]:
        """Check that a ticket that changes a front end and lists screens has a Playwright test task for them.

        Args:
            path (Path): The ``PLAN.md``.
            tasks (List[JsonTypes.Object]): Its tasks.

        Returns:
            List[str]: The problem found, or nothing.
        """
        ticket_id, root = path.parent.name, path.parents[3]
        ticket = path.parent / "TICKET.md"
        if not ticket.is_file() or not self.screens.touches_front_end(ticket_id, root):
            return []
        screens = self.screens.screens_of(self.screens.screens_section(ticket.read_text(encoding="utf-8")))
        if not screens:
            return []
        for task in tasks:
            files = task.get("files")
            if (
                task.get("agent") == PlanGraph.TEST_AGENT
                and isinstance(files, list)
                and any(isinstance(f, str) and self.E2E_FILE.match(f) for f in files)
            ):
                return []
        self.logger.debug("%s lists screens and no task writes their Playwright tests.", ticket_id)
        return [
            f"no {PlanGraph.TEST_AGENT} task writes the Playwright tests of {', '.join(screens)} in "
            "frontend/<app>/e2e/: the ticket lists them under 'Screens touched' (TKT-21)."
        ]

    def _tasks(self, path: Path) -> List[JsonTypes.Object]:
        """Return the tasks of a plan's json block.

        Args:
            path (Path): The ``PLAN.md``.

        Returns:
            List[JsonTypes.Object]: The tasks, none when the plan is missing or its block cannot be read.
        """
        blocks = self.JSON_BLOCK.findall(path.read_text(encoding="utf-8")) if path.is_file() else []
        try:
            data = json.loads(blocks[0]) if len(blocks) == 1 else []
        except json.JSONDecodeError as error:
            self.logger.debug("The json block of %s does not parse: %s.", path, type(error).__name__)
            data = []
        return [task for task in data if isinstance(task, dict)] if isinstance(data, list) else []

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_plan(self, path: Path, min_parallel: int) -> List[str]:
        """Check one ``PLAN.md``.

        Args:
            path (Path): The ``PLAN.md``.
            min_parallel (int): The number of tasks its widest wave must hold.

        Returns:
            List[str]: The problems found, in the order of the checks.
        """
        if not path.is_file():
            self.logger.debug("No plan at %s.", path)
            return [f"file not found: {path.name!r}."]
        text = path.read_text(encoding="utf-8")
        problems: List[str] = []
        lines = [line.strip() for line in text.splitlines()]
        if not any(line in self.STATUS_LINES for line in lines):
            found = next((line for line in lines if line.startswith(self.STATUS_PREFIX)), "none")
            problems.append(
                f"status line must be {self.STATUS_LINES[0]!r} or {self.STATUS_LINES[1]!r}: found {found!r}."
            )
        blocks = self.JSON_BLOCK.findall(text)
        if len(blocks) != 1:
            problems.append(f"expected exactly one json block: found {len(blocks)}.")
            return problems
        try:
            data = json.loads(blocks[0])
        except json.JSONDecodeError as error:
            self.logger.debug("The json block of %s does not parse: %s.", path, type(error).__name__)
            problems.append(f"the json block does not parse: {error}.")
            return problems
        if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
            problems.append("the json block must be an array of objects.")
            return problems
        problems.extend(self.graph.check_graph(data, min_parallel))
        problems.extend(self.folders.check_folder_names(data))
        problems.extend(self._check_screens(path, data))
        problems.extend(self.interfaces.check_interfaces(data))
        problems.extend(self.shared.check_shared_files(path.parents[3], data))
        problems.extend(self.importers.check_importers(path.parents[3], path.parent.name, data).problems)
        problems.extend(self.waits.check_waits(path.parents[3], path.parent.name, data))
        self.logger.info("Checked the plan %s: %d problems.", path, len(problems))
        return problems

    def importer_warnings(self, path: Path) -> List[str]:
        """Return the importers outside the ticket's areas that no task owns, which refuse nothing.

        Args:
            path (Path): The ``PLAN.md``.

        Returns:
            List[str]: One warning per file and name, none for a plan that cannot be read.
        """
        tasks = self._tasks(path)
        return self.importers.check_importers(path.parents[3], path.parent.name, tasks).warnings

    def stale_waits(self, path: Path, only: Set[str]) -> List[str]:
        """Return the briefs of some tasks that still wait for a ticket already done.

        Args:
            path (Path): The ``PLAN.md``.
            only (Set[str]): The task IDs, such as those of the wave about to run. Every task when empty.

        Returns:
            List[str]: One problem per task and ticket.
        """
        self.logger.debug("Stale waits of %s for %d tasks.", path, len(only))
        return self.waits.check_waits(path.parents[3], path.parent.name, self._tasks(path), only or None)
