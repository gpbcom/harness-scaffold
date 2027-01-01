from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Set, Tuple, Type

# First-party imports
from hscaffold.engine.orchestrator.fix.area.area import TicketArea
from hscaffold.engine.orchestrator.worktree.ownership.ownership import FileOwnership
from hscaffold.extension.pack.importer import ImporterScanner
from hscaffold.extension.pack.python.importer.importer import PythonImporterScanner
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.extension.pack.importer.importer import NameImporters
from hscaffold.module.ticket.plan.importer.exception import SEPlanImporterUnownedError


class PlanImporters:
    """Check that every file that imports a public name a plan changes has a task that owns it (REQ-T06-35).

    Attributes:
        SCANNERS (ClassVar[Tuple[Type[ImporterScanner], ...]]): The scanners of the language packs that have one.
        PROBLEM_LINE (ClassVar[str]): The problem of an unowned importer inside the ticket's areas.
        WARNING_LINE (ClassVar[str]): The warning of an unowned importer outside the ticket's areas.
        UNKNOWN_LINE (ClassVar[str]): The warning of a changed name that no language pack lists.
        UNLISTED_LINE (ClassVar[str]): The warning of a language pack that cannot list importers.
        ACTION (ClassVar[str]): What to do about a refused plan.
        root (Path): The root of the project.
        pack_ids (List[str]): The ids of the language packs of the project.
        scanners (List[ImporterScanner]): One scanner per pack that has one, in pack order.
        logger (Logger): The logger of the class.

    Notes:
        - The names are resolved against the listing of the ticket's areas and of every file of every task.
        - A change ``a.b.Class.method`` counts only the importers of ``a.b.Class`` that write ``.method`` or
          ``def method``.
        - A plan with no ``changes`` is not judged, and no file is read for it.
    """

    SCANNERS: ClassVar[Tuple[Type[ImporterScanner], ...]] = (PythonImporterScanner,)
    PROBLEM_LINE: ClassVar[str] = (
        "{path} imports {name}, which task {task} changes, and no task owns it: "
        "give it to a task, inside the ticket's areas."
    )
    WARNING_LINE: ClassVar[str] = (
        "{path} imports {name}, which task {task} changes, and no task owns it: "
        "it is outside the ticket's areas, so the plan is not refused."
    )
    UNKNOWN_LINE: ClassVar[str] = (
        "Task {task} changes {name}, whose importers no language pack lists, so the plan check refuses nothing for it."
    )
    UNLISTED_LINE: ClassVar[str] = (
        "The {pack} pack cannot list the importers of a name, so the plan check refuses nothing for its files."
    )
    ACTION: ClassVar[str] = "Give each of these files to a task, or leave the name out of changes."

    def __init__(self, root: Path, pack_ids: Sequence[str], logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            root (Path): The root of the project.
            pack_ids (Sequence[str]): The ids of the language packs of the project.
            logger (Optional[Logger]): The logger of the class.
        """
        self.root = root
        self.pack_ids: List[str] = list(pack_ids)
        self.scanners: List[ImporterScanner] = [
            scanner() for pack_id in self.pack_ids for scanner in self.SCANNERS if pack_id == scanner.PACK_ID
        ]
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _calls(self, path: str, method: str) -> bool:
        """Tell whether a file calls or defines a method.

        Args:
            path (str): The file, relative to the root.
            method (str): The method, empty for the whole name.

        Returns:
            bool: ``True`` for no method, or when the file writes ``.method`` or ``def method`` as a word.
        """
        if not method:
            return True
        text = (self.root / path).read_text(encoding="utf-8", errors="replace")
        found = bool(re.search(rf"(\.|\bdef ){re.escape(method)}\b", text))
        self.logger.debug("File %s writes the method %s: %s.", path, method, found)
        return found

    def _users(self, listing: Sequence[NameImporters], name: str) -> Optional[List[str]]:
        """Find the files that a change of a name concerns.

        Args:
            listing (Sequence[NameImporters]): The listed names.
            name (str): ``package.module.Name`` or ``package.module.Class.method``.

        Returns:
            Optional[List[str]]: The sorted importers, or ``None`` when no listed name matches.
        """
        found = [entry for entry in listing if entry.name == name]
        method = ""
        if not found:
            owner, _, method = name.rpartition(".")
            found = [entry for entry in listing if entry.name == owner]
        if not found:
            self.logger.debug("No listed name matches %s.", name)
            return None
        users = sorted({path for entry in found for path in entry.importers})
        return [path for path in users if self._calls(path, method)]

    def _findings(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> Tuple[List[str], List[str], List[str]]:
        """Judge the importers of every changed name of a plan.

        Args:
            tasks (Sequence[PlanTask]): The plan's tasks, in plan order.
            areas (Sequence[str]): The areas of the ticket.

        Returns:
            Tuple[List[str], List[str], List[str]]: The problems, the warnings about names, and the ids of the
            tasks that have a problem.
        """
        problems: List[str] = []
        warnings: List[str] = []
        task_ids: List[str] = []
        if not any(task.changes for task in tasks):
            self.logger.debug("The plan lists no changed name.")
            return problems, warnings, task_ids
        listing = self.listing([*areas, *(path for task in tasks for path in task.files)])
        ownership = FileOwnership({task.id: task.files for task in tasks})
        area = TicketArea(areas)
        told: Set[Tuple[str, str]] = set()
        unknown: Set[str] = set()
        for task in tasks:
            for name in task.changes:
                users = self._users(listing, name)
                if users is None:
                    if name not in unknown:
                        unknown.add(name)
                        warnings.append(self.UNKNOWN_LINE.format(task=task.id, name=name))
                    continue
                for path in users:
                    if (path, name) in told or ownership.owner(path) is not None:
                        continue
                    told.add((path, name))
                    if not area.holds(path):
                        warnings.append(self.WARNING_LINE.format(path=path, name=name, task=task.id))
                        continue
                    problems.append(self.PROBLEM_LINE.format(path=path, name=name, task=task.id))
                    if task.id not in task_ids:
                        task_ids.append(task.id)
        self.logger.info("Checked the importers: %d problems, %d warnings.", len(problems), len(warnings))
        return problems, warnings, task_ids

    ############################
    # Publicly Exposed Methods #
    ############################

    def unlisted(self) -> List[str]:
        """Give the language packs that cannot list importers.

        Returns:
            List[str]: The pack ids with no scanner, in order.
        """
        listed = {scanner.PACK_ID for scanner in self.scanners}
        unlisted = [pack_id for pack_id in self.pack_ids if pack_id not in listed]
        self.logger.debug("%d packs cannot list importers.", len(unlisted))
        return unlisted

    def listing(self, paths: Sequence[str]) -> List[NameImporters]:
        """List the public names of some paths, with the files that import them.

        Args:
            paths (Sequence[str]): The files, and folders ending with ``/``, relative to the root.

        Returns:
            List[NameImporters]: The names of every scanner, sorted by name.
        """
        found = [entry for scanner in self.scanners for entry in scanner.importers(self.root, paths)]
        self.logger.debug("Listed %d names.", len(found))
        return sorted(found, key=lambda entry: (entry.name, entry.file))

    def problems(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]:
        """Give the unowned importers inside the ticket's areas.

        Args:
            tasks (Sequence[PlanTask]): The plan's tasks, in plan order.
            areas (Sequence[str]): The areas of the ticket.

        Returns:
            List[str]: One line per file and changed name.
        """
        return self._findings(tasks, areas)[0]

    def warnings(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> List[str]:
        """Give what the check does not refuse but says.

        Args:
            tasks (Sequence[PlanTask]): The plan's tasks, in plan order.
            areas (Sequence[str]): The areas of the ticket.

        Returns:
            List[str]: The unlisted packs, then the unknown names and the unowned importers outside the areas.
        """
        unlisted = [self.UNLISTED_LINE.format(pack=pack_id) for pack_id in self.unlisted()]
        found = self._findings(tasks, areas)[1]
        self.logger.debug("Giving %d warnings.", len(unlisted) + len(found))
        return [*unlisted, *found]

    def check(self, tasks: Sequence[PlanTask], areas: Sequence[str]) -> None:
        """Refuse a plan that leaves an importer inside the ticket's areas without an owner.

        Args:
            tasks (Sequence[PlanTask]): The plan's tasks, in plan order.
            areas (Sequence[str]): The areas of the ticket.

        Raises:
            SEPlanImporterUnownedError: If a file inside the areas imports a changed name and no task owns it.
        """
        problems, _, task_ids = self._findings(tasks, areas)
        if not problems:
            self.logger.debug("Every importer inside the areas has an owner.")
            return
        self.logger.error("Refused the plan: %d importers of tasks %s have no owner.", len(problems), task_ids)
        raise SEPlanImporterUnownedError(
            cause=" ".join(problems), action=self.ACTION, task_ids=task_ids, field="changes"
        )
