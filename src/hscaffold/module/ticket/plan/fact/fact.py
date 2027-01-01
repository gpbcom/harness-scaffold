from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional, Set

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.ticket.plan.holding.holding import TicketHolding
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.importer.importer import PlanImporters


class PlannerFacts:
    """The facts the planner must know before it plans, such as the files other open tickets hold (UC-F5-02, step 3).

    Attributes:
        FILE_NAME (ClassVar[str]): The file, relative to the folder of the ticket.
        WHERE_PATH (ClassVar[re.Pattern[str]]): A path between backticks in the ``where`` of a row.
        IMPORTERS_TITLE (ClassVar[str]): The title of the section of the importers.
        IMPORTERS_RULE (ClassVar[str]): What the planner must do about the listed names.
        NO_PACK_LINE (ClassVar[str]): The line of the section when no importers reader was given.
        root (Path): The root of the project.
        tickets (Path): The folder of the tickets.
        text_file (TextFile): The writer of the file.
        importers (Optional[PlanImporters]): Lists the importers, ``None`` when no language pack was given.
        logger (Logger): The logger of the class.

    Notes:
        - The facts are gathered by script, so the same inputs give the same bytes: no time, everything sorted.
        - The language packs declare no folder limit yet,
          so a folder is given with its number of files and no verdict.
        - The files held only inform: the start rule that holds a run is not here, and nothing is refused.
        - An open ticket has a ``PLAN.md`` whose push line is not ``APPROVED``.
        - A plan that cannot be read is logged at ``WARNING`` and skipped.
    """

    FILE_NAME: ClassVar[str] = "tests-evidences/planner-facts.md"
    WHERE_PATH: ClassVar[re.Pattern[str]] = re.compile(r"`([^`]+)`")
    IMPORTERS_TITLE: ClassVar[str] = "## Importers"
    IMPORTERS_RULE: ClassVar[str] = (
        "A task that renames, moves or removes one of these names, or gives it another signature, lists it in its "
        "`changes`, and every file that imports it inside the ticket's areas is given to a task, "
        "or the plan is refused."
    )
    NO_PACK_LINE: ClassVar[str] = "No language pack was given, so no importer is listed."

    def __init__(
        self,
        root: Path,
        tickets: Path,
        text_file: Optional[TextFile] = None,
        importers: Optional[PlanImporters] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the writer.

        Args:
            root (Path): The root of the project.
            tickets (Path): The folder of the tickets.
            text_file (Optional[TextFile]): The text file to use, a new one when ``None``.
            importers (Optional[PlanImporters]): Lists the importers, none listed when ``None``.
            logger (Optional[Logger]): The logger of the class.
        """
        self.root = root
        self.tickets = tickets
        self.text_file = text_file if text_file else TextFile()
        self.importers = importers
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _open(self, held: List[TicketHolding]) -> List[str]:
        """Write the section of the open tickets.

        Args:
            held (List[TicketHolding]): The files of each other open ticket.

        Returns:
            List[str]: The lines.
        """
        lines = ["## Open tickets", ""]
        for item in held:
            files = ", ".join(f"`{path}`" for path in item.files) if item.files else "no file"
            lines.append(f"- {item.ticket}: {files}")
        self.logger.debug("Writing %d open tickets.", len(held))
        return lines if held else [*lines, "None."]

    def _shared(self, held: List[TicketHolding]) -> List[str]:
        """Write the section of the files several open tickets hold.

        Args:
            held (List[TicketHolding]): The files of each other open ticket.

        Returns:
            List[str]: The lines.
        """
        owners: Dict[str, List[str]] = {}
        for item in held:
            for path in item.files:
                owners.setdefault(path, []).append(item.ticket)
        lines = ["## Shared files", ""]
        shared = [f"- `{path}`: {', '.join(owners[path])}" for path in sorted(owners) if len(owners[path]) > 1]
        self.logger.debug("Writing %d shared files.", len(shared))
        return [*lines, *shared] if shared else [*lines, "None."]

    def _folders(self, row: RoadmapTicketRow) -> List[str]:
        """Write the section of the folders of the row's ``where``.

        Args:
            row (RoadmapTicketRow): The ticket's row.

        Returns:
            List[str]: The lines.
        """
        paths = sorted({path.replace("\\", "/") for path in self.WHERE_PATH.findall(row.where)})
        lines = ["## Folders", ""]
        for path in paths:
            folder = self.root / path
            if folder.is_dir():
                count = sum(1 for child in folder.iterdir() if child.is_file())
                lines.append(f"- `{path.rstrip('/')}`: {count} files")
            elif path.endswith("/"):
                lines.append(f"- `{path.rstrip('/')}`: new")
        self.logger.debug("Writing %d folders.", len(lines) - 2)
        return lines if len(lines) > 2 else [*lines, "None."]

    def _areas(self, row: RoadmapTicketRow) -> List[str]:
        """Read the areas of the row's ``where``, as ``StartArea`` cannot be imported here.

        Args:
            row (RoadmapTicketRow): The ticket's row.

        Returns:
            List[str]: The sorted paths, a folder below the root written with one trailing ``/``.
        """
        areas: Set[str] = set()
        for found in self.WHERE_PATH.findall(row.where):
            path = found.replace("\\", "/")
            relative = PurePosixPath(path)
            below = bool(relative.parts) and not relative.is_absolute() and ".." not in relative.parts
            areas.add(f"{relative}/" if below and (self.root / relative).is_dir() else path)
        self.logger.debug("Read %d areas.", len(areas))
        return sorted(areas)

    def _imported(self, row: RoadmapTicketRow) -> List[str]:
        """Write the section of the importers of the names of the row's areas.

        Args:
            row (RoadmapTicketRow): The ticket's row.

        Returns:
            List[str]: The lines.
        """
        lines = [self.IMPORTERS_TITLE, "", self.IMPORTERS_RULE, ""]
        if self.importers is None:
            self.logger.debug("No language pack was given.")
            return [*lines, self.NO_PACK_LINE]
        listed: List[str] = []
        for entry in self.importers.listing(self._areas(row)):
            users = ", ".join(f"`{path}`" for path in entry.importers) if entry.importers else "no importer"
            listed.append(f"- `{entry.name}` (`{entry.file}`): {users}")
        listed += [f"- {self.importers.UNLISTED_LINE.format(pack=pack)}" for pack in self.importers.unlisted()]
        self.logger.debug("Writing %d lines of importers.", len(listed))
        return [*lines, *listed] if listed else [*lines, "None."]

    def _interfaces(self, folder: Path) -> Optional[List[str]]:
        """Read the interfaces a plan pins.

        Args:
            folder (Path): The folder of the prerequisite.

        Returns:
            Optional[List[str]]: The interfaces in task order, or ``None`` when the plan is missing or unreadable.
        """
        plan = TicketPlanFile(folder)
        if not plan.exists():
            self.logger.debug("No plan for %s.", folder.name)
            return None
        try:
            return [task.interface for task in plan.tasks() if task.interface]
        except SETicketPlanUnreadable:
            self.logger.warning("The plan of %s is unreadable.", folder.name)
            return None

    def _prerequisites(self, row: RoadmapTicketRow) -> List[str]:
        """Write the section of the prerequisites.

        Args:
            row (RoadmapTicketRow): The ticket's row.

        Returns:
            List[str]: The lines.
        """
        lines = ["## Prerequisites", ""]
        for prerequisite in sorted(row.prerequisites):
            interfaces = self._interfaces(self.tickets / prerequisite)
            if interfaces is None:
                lines.append(f"- {prerequisite}: plan not known")
                continue
            lines.append(f"- {prerequisite}: {len(interfaces)} pinned interfaces")
            for interface in interfaces:
                longest = max((len(run) for run in re.findall(r"~+", interface)), default=0)
                fence = "~" * max(4, longest + 1)
                lines += ["", f"{fence}text", interface, fence]
        self.logger.debug("Writing %d prerequisites.", len(row.prerequisites))
        return lines if row.prerequisites else [*lines, "None."]

    def _held_files(self, folder: Path) -> Optional[List[str]]:
        """Read the files of one ticket's plan if the ticket is open.

        Args:
            folder (Path): The folder of the ticket.

        Returns:
            Optional[List[str]]: The sorted files, or ``None``
                when the ticket is not open or its plan is unreadable.
        """
        plan = TicketPlanFile(folder)
        if not plan.exists():
            self.logger.debug("No plan in %s.", folder)
            return None
        try:
            if plan.push() == "APPROVED":
                self.logger.debug("The push of %s is approved.", folder.name)
                return None
            tasks = plan.tasks()
        except SETicketPlanUnreadable:
            self.logger.warning("Skipped the unreadable plan of %s.", folder.name)
            return None
        return sorted({path for task in tasks for path in task.files})

    ############################
    # Publicly Exposed Methods #
    ############################

    def held(self, ticket_id: str) -> List[TicketHolding]:
        """Give the files each other open ticket lists.

        Args:
            ticket_id (str): The ticket asked about, which is left out.

        Returns:
            List[TicketHolding]: Each other open ticket, sorted by ticket, with its sorted files.
        """
        held: List[TicketHolding] = []
        if not self.tickets.is_dir():
            self.logger.debug("No tickets folder at %s.", self.tickets)
            return held
        for folder in sorted(self.tickets.iterdir()):
            if folder.name == ticket_id or not folder.is_dir():
                continue
            files = self._held_files(folder)
            if files is not None:
                held.append(TicketHolding(ticket=folder.name, files=files))
        self.logger.debug("Found %d other open tickets.", len(held))
        return held

    def holders(self, ticket_id: str, files: List[str]) -> List[str]:
        """Name each other open ticket that holds one of the files.

        Args:
            ticket_id (str): The ticket asked about, which is left out.
            files (List[str]): The files to look for.

        Returns:
            List[str]: One ``T1.02 (<file>, <file>)`` per ticket, with its shared files sorted.
        """
        wanted = set(files)
        holders: List[str] = []
        for item in self.held(ticket_id):
            shared = [path for path in item.files if path in wanted]
            if shared:
                holders.append(f"{item.ticket} ({', '.join(shared)})")
        self.logger.debug("Found %d holders of %d files.", len(holders), len(files))
        return holders

    def write(self, row: RoadmapTicketRow) -> Path:
        """Write the planner's facts of a ticket.

        Args:
            row (RoadmapTicketRow): The ticket's row.

        Returns:
            Path: The file written.
        """
        held = self.held(row.id)
        lines = [f"# Planner facts of {row.id}", ""]
        sections = (
            self._open(held),
            self._shared(held),
            self._folders(row),
            self._prerequisites(row),
            self._imported(row),
        )
        for section in sections:
            lines += [*section, ""]
        path = self.tickets / row.id / self.FILE_NAME
        self.text_file.write(path, "\n".join(lines))
        self.logger.info("Wrote the planner facts of %s to %s.", row.id, path)
        return path
