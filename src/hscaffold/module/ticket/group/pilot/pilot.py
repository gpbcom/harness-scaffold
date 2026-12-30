from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.start.rule.area.area import StartArea


class TicketPilots:
    """The pilot tickets of a phase, one for each kind of area that the phase opens (BR-F5-17, D63).

    Attributes:
        UNKINDED (ClassVar[Tuple[str, ...]]): The first folders that are no kind of area: every ticket writes some.
        areas (StartArea): The reader of the areas of a row.
        logger (Logger): The logger of the class.

    Notes:
        - The kind of an area is its first folder, such as ``frontend``. A single file has none.
        - A kind is new when no ticket of an earlier phase has it, and rehearsed once a ticket of the phase with it is
          merged.
    """

    UNKINDED: ClassVar[Tuple[str, ...]] = ("docs",)

    def __init__(self, root: Path, areas: Optional[StartArea] = None, logger: Optional[Logger] = None) -> None:
        """Create the chooser of the pilots.

        Args:
            root (Path): The root of the project.
            areas (Optional[StartArea]): The reader of the areas, one of ``root`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.areas = areas if areas else StartArea(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _order(self, ticket: str) -> Tuple[int, ...]:
        """Give the place of a ticket in the order of the roadmap.

        Args:
            ticket (str): The ticket ID, as ``T5.06``.

        Returns:
            Tuple[int, ...]: The phase, then the number.
        """
        return tuple(int(part) for part in ticket.removeprefix("T").split("."))

    def _depth(self, ticket: str, rows: Dict[str, RoadmapTicketRow], depths: Dict[str, int]) -> int:
        """Count the prerequisites of the phase before a ticket, along its longest chain.

        Args:
            ticket (str): The ticket ID.
            rows (Dict[str, RoadmapTicketRow]): The rows of the phase, by ID.
            depths (Dict[str, int]): The counts already found, completed by this call.

        Returns:
            int: The count, 0 for a ticket with no prerequisite in the phase.

        Notes:
            A ticket is noted before its prerequisites are read, so that a cycle ends.
        """
        if ticket not in depths:
            depths[ticket] = 0
            found = [self._depth(item, rows, depths) for item in rows[ticket].prerequisites if item in rows]
            depths[ticket] = 1 + max(found, default=-1)
            self.logger.debug("%s has %d prerequisites of its phase before it.", ticket, depths[ticket])
        return depths[ticket]

    ############################
    # Publicly Exposed Methods #
    ############################

    def kind(self, area: str) -> str:
        """Give the kind of an area.

        Args:
            area (str): An area, a folder ending with ``/`` or a file.

        Returns:
            str: The first folder of a folder area, empty for a file or a folder of ``UNKINDED``.
        """
        first, separator, _ = area.partition("/")
        if not separator or not area.endswith("/") or first in self.UNKINDED:
            self.logger.debug("The area %s has no kind.", area)
            return ""
        return first

    def kinds(self, row: RoadmapTicketRow) -> Set[str]:
        """Give the kinds of the areas of a row.

        Args:
            row (RoadmapTicketRow): The ticket's row.

        Returns:
            Set[str]: The kinds, empty when no area has one.
        """
        found = {self.kind(area) for area in self.areas.paths(row)} - {""}
        self.logger.debug("%s has %d kinds of area.", row.id, len(found))
        return found

    def pilots(
        self, phase_rows: Sequence[RoadmapTicketRow], earlier_rows: Sequence[RoadmapTicketRow], merged: Set[str]
    ) -> List[str]:
        """Name the pilot of each new kind of area of a phase that is not rehearsed yet.

        Args:
            phase_rows (Sequence[RoadmapTicketRow]): The rows of the phase.
            earlier_rows (Sequence[RoadmapTicketRow]): The rows of the phases before it.
            merged (Set[str]): The IDs of the merged tickets.

        Returns:
            List[str]: The pilot IDs, each once, in the order of the roadmap, empty when every new kind is rehearsed.

        Notes:
            The pilot of a kind is its ticket with the fewest prerequisites of the phase before it along its longest
            chain, then the fewest areas, then the lowest ID.
        """
        rows = {row.id: row for row in phase_rows}
        kinds = {ticket: self.kinds(row) for ticket, row in rows.items()}
        earlier = {kind for row in earlier_rows for kind in self.kinds(row)}
        rehearsed = {kind for ticket, found in kinds.items() if ticket in merged for kind in found}
        depths: Dict[str, int] = {}
        ranks = {
            ticket: (self._depth(ticket, rows, depths), len(self.areas.paths(rows[ticket])), self._order(ticket))
            for ticket in sorted(rows, key=self._order)
        }
        pilots = {
            min((ticket for ticket in rows if kind in kinds[ticket]), key=ranks.__getitem__)
            for kind in set().union(*kinds.values()) - earlier - rehearsed
        }
        self.logger.info("Named %d pilot tickets.", len(pilots))
        return sorted(pilots, key=self._order)
