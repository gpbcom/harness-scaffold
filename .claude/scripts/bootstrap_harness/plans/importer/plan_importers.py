from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.importer.source_importers import SourceImporters
from bootstrap_harness.plans.importer.ticket_areas import TicketAreas
from bootstrap_harness.plans.models.importer_findings import ImporterFindings
from bootstrap_harness.plans.models.source_index import SourceIndex
from bootstrap_harness.plans.paths.plan_file_globs import PlanFileGlobs


class PlanImporters:
    """Every file that imports a public name a plan changes has a task that owns it (TKT-3, TKT-4).

    Attributes:
        CHANGES_KEY (str): The field of a task that lists the public names it changes for their callers.
        sources (SourceImporters): Reads the importers of the tree.
        areas (TicketAreas): The areas of the ticket.
        globs (PlanFileGlobs): Tells whether a task's ``files`` entry covers a path.
        logger (Logger): Logger instance.

    Notes:
        - A task lists under ``changes`` each public name of a file it owns whose callers must change with it: renamed,
          moved, removed, or given another signature (made a coroutine included), as ``package.module.Name`` or
          ``package.module.Class.method``. A plan with no ``changes``, one written before the field, is not judged.
        - For a method, only the importers of its class that call or define it are read.
        - An importer inside the ticket's areas that no task owns refuses the plan: the run would meet it as a file no
          task owns. One outside them is a warning: its change may be another ticket's.
    """

    CHANGES_KEY: ClassVar[str] = "changes"

    def __init__(
        self,
        sources: Optional[SourceImporters] = None,
        areas: Optional[TicketAreas] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            sources (Optional[SourceImporters]): Reads the importers. Defaults to a new one.
            areas (Optional[TicketAreas]): The areas of the ticket. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.sources = sources if sources else SourceImporters()
        self.areas = areas if areas else TicketAreas()
        self.globs = PlanFileGlobs()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _listed(self, task: JsonTypes.Object, key: str) -> List[str]:
        """Return a list of strings a task holds.

        Args:
            task (JsonTypes.Object): The task.
            key (str): The field.

        Returns:
            List[str]: Its non-empty strings, without backticks or a leading ``./``.
        """
        value = task.get(key)
        if not isinstance(value, list):
            return []
        return [v.strip().strip("`").removeprefix("./") for v in value if isinstance(v, str) and v.strip()]

    def _resolve(self, index: SourceIndex, dotted: str) -> Optional[Tuple[str, str, str]]:
        """Split a changed name into its module, its name and its method, when the tree holds it.

        Args:
            index (SourceIndex): The names of the tree.
            dotted (str): ``package.module.Name`` or ``package.module.Class.method``.

        Returns:
            Optional[Tuple[str, str, str]]: The defining module, the name and the method (empty when none), or
            ``None`` when the tree holds no such public name.
        """
        parts = dotted.split(".")
        for size in (1, 2):
            module, rest = ".".join(parts[:-size]), parts[-size:]
            if not module:
                break
            origin = self.sources.origin(index.aliases, (module, rest[0]))
            if origin[1] in index.defined.get(origin[0], set()):
                return origin[0], origin[1], rest[1] if size == 2 else ""
        self.logger.debug("%s is no public name of the tree.", dotted)
        return None

    def _calls(self, root: Path, path: str, method: str) -> bool:
        """Tell whether a file calls or defines a method.

        Args:
            root (Path): The tree.
            path (str): The file.
            method (str): The method, empty for the whole name.

        Returns:
            bool: ``True`` for no method, or when the file writes ``.method`` or ``def method``.
        """
        if not method:
            return True
        text = (root / path).read_text(encoding="utf-8")
        return bool(re.search(rf"(\.|\bdef ){re.escape(method)}\b", text))

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_importers(self, root: Path, ticket: str, tasks: List[JsonTypes.Object]) -> ImporterFindings:
        """Check the owners of the files that import the names the plan changes.

        Args:
            root (Path): The repository root.
            ticket (str): The ticket ID.
            tasks (List[JsonTypes.Object]): The plan's tasks.

        Returns:
            ImporterFindings: The problems and the warnings.
        """
        changed = [(str(task.get("id")), name) for task in tasks for name in self._listed(task, self.CHANGES_KEY)]
        findings = ImporterFindings([], [])
        if not changed:
            self.logger.debug("The plan of %s lists no changed name.", ticket)
            return findings
        index = self.sources.read(root)
        areas: Set[str] = self.areas.areas(root, ticket)
        entries = [entry for task in tasks for entry in self._listed(task, "files")]
        told: Set[Tuple[str, str]] = set()
        for task_id, dotted in changed:
            found = self._resolve(index, dotted)
            if found is None:
                findings.problems.append(
                    f"task {task_id}: its 'changes' names {dotted}, no public class or function of src/ or tests/: "
                    "write it as package.module.Name, or leave out a name the task creates (TKT-3)."
                )
                continue
            module, name, method = found
            label = f"{name}.{method}" if method else name
            for path in sorted(index.importers.get((module, name), set())):
                if (path, label) in told or any(self.globs.covers(e, path) for e in entries):
                    continue
                if not self._calls(root, path, method):
                    continue
                told.add((path, label))
                said = f"{path} imports {label}, which task {task_id} changes, and no task owns it"
                if self.areas.holds(areas, path):
                    findings.problems.append(f"{said}: give it to a task, inside the ticket's areas (TKT-3, TKT-4).")
                else:
                    findings.warnings.append(f"{said}: it is outside the ticket's areas, so the plan is not refused.")
        self.logger.info(
            "Checked the importers of %s: %d problems, %d warnings.",
            ticket,
            len(findings.problems),
            len(findings.warnings),
        )
        return findings
