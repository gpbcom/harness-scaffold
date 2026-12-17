from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.fact.holding.holding import TicketHolding


class PlannerFacts:
    """The facts the planner must know before it plans, gathered by script (UC-F5-02, step 3, error flow 5).

    Attributes:
        FILE_NAME (ClassVar[str]): The file, relative to the folder of the ticket.
        WHERE_PATH (ClassVar[re.Pattern[str]]): A path between backticks in the ``where`` of a row.
        root (Path): The root of the project.
        tickets (Path): The folder of the tickets.
        holding (TicketHolding): The reader of the other plans.
        text_file (TextFile): The writer of the file.
        logger (Logger): The logger of the class.

    Notes:
        - The same inputs give the same bytes: no time, everything sorted.
        - The language packs declare no folder limit yet,
          so a folder is given with its number of files and no verdict.
    """

    FILE_NAME: ClassVar[str] = "tests-evidences/planner-facts.md"
    WHERE_PATH: ClassVar[re.Pattern[str]] = re.compile(r"`([^`]+)`")

    def __init__(
        self,
        root: Path,
        tickets: Path,
        holding: Optional[TicketHolding] = None,
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the writer.

        Args:
            root (Path): The root of the project.
            tickets (Path): The folder of the tickets.
            holding (Optional[TicketHolding]): The holding reader, a new one when ``None``.
            text_file (Optional[TextFile]): The text file to use, a new one when ``None``.
            logger (Optional[Logger]): The logger of the class.
        """
        self.root = root
        self.tickets = tickets
        self.holding = holding if holding else TicketHolding(tickets)
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _open(self, held: Dict[str, List[str]]) -> List[str]:
        """Write the section of the open tickets.

        Args:
            held (Dict[str, List[str]]): The files of each other open ticket.

        Returns:
            List[str]: The lines.
        """
        lines = ["## Open tickets", ""]
        for other, files in held.items():
            lines.append(f"- {other}: {', '.join(f'`{path}`' for path in files) if files else 'no file'}")
        self.logger.debug("Writing %d open tickets.", len(held))
        return lines if held else [*lines, "None."]

    def _shared(self, held: Dict[str, List[str]]) -> List[str]:
        """Write the section of the files several open tickets hold.

        Args:
            held (Dict[str, List[str]]): The files of each other open ticket.

        Returns:
            List[str]: The lines.
        """
        owners: Dict[str, List[str]] = {}
        for other, files in held.items():
            for path in files:
                owners.setdefault(path, []).append(other)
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

    ############################
    # Publicly Exposed Methods #
    ############################

    def write(self, row: RoadmapTicketRow) -> Path:
        """Write the planner's facts of a ticket.

        Args:
            row (RoadmapTicketRow): The ticket's row.

        Returns:
            Path: The file written.
        """
        held = self.holding.held(row.id)
        lines = [f"# Planner facts of {row.id}", ""]
        for section in (self._open(held), self._shared(held), self._folders(row), self._prerequisites(row)):
            lines += [*section, ""]
        path = self.tickets / row.id / self.FILE_NAME
        self.text_file.write(path, "\n".join(lines))
        self.logger.info("Wrote the planner facts of %s to %s.", row.id, path)
        return path
