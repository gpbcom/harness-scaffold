from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from re import Pattern
from re import compile as compile_pattern
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.board.board.exception import (
    SEBoardCreationRoadmapMalformed,
    SEBoardCreationRoadmapMissing,
)
from hscaffold.module.ticket.exception import SETicketRoadmapUnreadable
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap


class BoardOutline:
    """The phases, epics and tickets of the roadmap, as ordered board records (UC-F6-01, BR-F6-05).

    Attributes:
        PHASE_PREFIX (ClassVar[Pattern[str]]): The ``P<n>: `` that starts the title of a phase page.
        TICKET_PARTS (ClassVar[Pattern[str]]): The phase number and the ticket number of a ticket id.
        EPIC_PARTS (ClassVar[Pattern[str]]): The phase number and the epic number of an epic id.
        root (Path): The project root.
        roadmap (Roadmap): The reader of the roadmap.
        logger (Logger): The logger of the outline.
    """

    PHASE_PREFIX: ClassVar[Pattern[str]] = compile_pattern(r"^P\d+:\s*")
    TICKET_PARTS: ClassVar[Pattern[str]] = compile_pattern(r"^T(\d+)\.(\d+)$")
    EPIC_PARTS: ClassVar[Pattern[str]] = compile_pattern(r"^E(\d+)\.(\d+)$")

    def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None:
        """Create the outline.

        Args:
            root (Path): The project root.
            roadmap (Optional[Roadmap]): The roadmap reader, a new one on the root when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.roadmap = roadmap if roadmap else Roadmap(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_pages(self) -> None:
        """Check that the phases folder holds a page.

        Raises:
            SEBoardCreationRoadmapMissing: If the phases folder holds no ``*.md`` page.
        """
        folder = self.root / Roadmap.PHASES_FOLDER
        if not (folder.is_dir() and any(folder.glob("*.md"))):
            self.logger.error("No phase page in %s.", Roadmap.PHASES_FOLDER)
            raise SEBoardCreationRoadmapMissing(
                f"No phase page in {Roadmap.PHASES_FOLDER}.",
                "Run the command at the root of a project that holds the roadmap.",
            )
        self.logger.debug("The phases folder holds pages.")

    def _rows(self) -> List[RoadmapTicketRow]:
        """Read the ticket rows.

        Returns:
            List[RoadmapTicketRow]: The rows.

        Raises:
            SEBoardCreationRoadmapMalformed: If the roadmap cannot be read.
        """
        try:
            return self.roadmap.rows()
        except SETicketRoadmapUnreadable as error:
            self.logger.error("Cannot read the roadmap: %s", error.cause)
            raise SEBoardCreationRoadmapMalformed(
                f"The roadmap is unreadable: {error.cause}",
                "Fix the phase pages and the ticket graph.",
            ) from error

    def _faults(self, rows: List[RoadmapTicketRow]) -> List[str]:
        """List the faults of the rows.

        Args:
            rows (List[RoadmapTicketRow]): The rows.

        Returns:
            List[str]: One fault per row without epic and per unknown prerequisite.
        """
        known = {row.id for row in rows}
        faults: List[str] = []
        for row in rows:
            if not row.epic:
                faults.append(f"{row.id} has no epic in {row.phase_page}")
            for prerequisite in row.prerequisites:
                if prerequisite not in known:
                    faults.append(f"{row.id} has the unknown prerequisite {prerequisite} in {Roadmap.GRAPH_FILE}")
        self.logger.debug("Found %d faults.", len(faults))
        return faults

    def _phase_number(self, ticket_id: str) -> int:
        """Give the phase number of a ticket id.

        Args:
            ticket_id (str): The ticket id.

        Returns:
            int: The phase number, ``0`` when the id has no known shape.
        """
        found = self.TICKET_PARTS.match(ticket_id)
        self.logger.debug("Read the phase of %s.", ticket_id)
        return int(found.group(1)) if found else 0

    def _epic_order(self, epic_id: str) -> Tuple[int, int]:
        """Give the sort key of an epic id.

        Args:
            epic_id (str): The epic id.

        Returns:
            Tuple[int, int]: The phase number and the epic number.
        """
        found = self.EPIC_PARTS.match(epic_id)
        self.logger.debug("Sorting the epic %s.", epic_id)
        return (int(found.group(1)), int(found.group(2))) if found else (0, 0)

    def _build(self, rows: List[RoadmapTicketRow]) -> List[BoardRecord]:
        """Build the records of the rows.

        Args:
            rows (List[RoadmapTicketRow]): The valid rows, ordered by phase then number.

        Returns:
            List[BoardRecord]: The phases, then the epics, then the tickets.
        """
        self.logger.debug("Building the records of %d rows.", len(rows))
        phases: Dict[int, str] = {}
        epics: Dict[str, Tuple[str, int]] = {}
        for row in rows:
            number = self._phase_number(row.id)
            phases.setdefault(number, self.PHASE_PREFIX.sub("", row.phase_title))
            epic_id, _, epic_title = (row.epic or "").partition(" ")
            epics.setdefault(epic_id, (epic_title, number))
        records = [
            BoardRecord(roadmap_id=f"P{number}", kind=BoardItemKind.PHASE, title=phases[number], milestone=f"P{number}")
            for number in sorted(phases)
        ]
        records.extend(
            BoardRecord(
                roadmap_id=epic_id,
                kind=BoardItemKind.EPIC,
                title=epics[epic_id][0],
                parent=f"P{epics[epic_id][1]}",
                milestone=f"P{epics[epic_id][1]}",
            )
            for epic_id in sorted(epics, key=self._epic_order)
        )
        records.extend(
            BoardRecord(
                roadmap_id=row.id,
                kind=BoardItemKind.TICKET,
                title=row.title,
                parent=(row.epic or "").partition(" ")[0],
                blocked_by=list(row.prerequisites),
                milestone=f"P{self._phase_number(row.id)}",
            )
            for row in rows
        )
        return records

    ############################
    # Publicly Exposed Methods #
    ############################

    def records(self) -> List[BoardRecord]:
        """Build the board records of every phase, epic and ticket.

        Returns:
            List[BoardRecord]: The phases by number, the epics by number, then the tickets by phase and number.

        Raises:
            SEBoardCreationRoadmapMissing: If the phases folder holds no page.
            SEBoardCreationRoadmapMalformed: If the roadmap is unreadable, a ticket has no epic or a
                prerequisite is no ticket row.
        """
        self._check_pages()
        rows = self._rows()
        faults = self._faults(rows)
        if faults:
            self.logger.error("The roadmap is malformed: %s.", "; ".join(faults))
            raise SEBoardCreationRoadmapMalformed(
                f"The roadmap is malformed: {'; '.join(faults)}.",
                "Fix the phase pages and the ticket graph.",
            )
        records = self._build(rows)
        self.logger.info("Read %d board records.", len(records))
        return records
