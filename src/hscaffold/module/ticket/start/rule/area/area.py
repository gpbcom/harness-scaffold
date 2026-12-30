from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Set

# First-party imports
from hscaffold.model.module.ticket.row.exception import SEInvalidRoadmapTicketRowException
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.exception import SETicketRoadmapUnreadable, SETicketUnknown
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap
from hscaffold.module.ticket.plan.fact.fact import PlannerFacts


class StartArea:
    """The areas a ticket locks for the start rule, read from its roadmap row (BR-F5-08, D63).

    Attributes:
        root (Path): The root of the project.
        roadmap (Roadmap): The reader of the roadmap.
        logger (Logger): The logger of the class.

    Notes:
        - A folder ends with ``/``, so it locks everything below it.
        - **A file at the repository root, such as ``mkdocs.yml``, locks that file only,** never the folders of the
          other paths of the area.
    """

    def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the areas.

        Args:
            root (Path): The root of the project.
            roadmap (Optional[Roadmap]): The reader of the roadmap, one of ``root`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.roadmap = roadmap if roadmap else Roadmap(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def paths(self, row: RoadmapTicketRow) -> List[str]:
        """Give the areas of a row, the paths between backticks in its ``where``.

        Args:
            row (RoadmapTicketRow): The ticket's row.

        Returns:
            List[str]: The areas, sorted, each once, written with ``/``.

        Notes:
            - A path ending with ``/``, or naming a folder below the root, is written with one trailing ``/``.
            - Any other path is kept as written and locks exactly one file.
            - An empty path and ``*`` are skipped.
        """
        areas: Set[str] = set()
        for found in PlannerFacts.WHERE_PATH.findall(row.where):
            path = found.replace("\\", "/").removeprefix("./")
            name = path.rstrip("/")
            if name in ("", "*"):
                self.logger.debug("Skipped an area of %s that names no path.", row.id)
                continue
            is_folder = path.endswith("/") or (self.root / name).is_dir()
            areas.add(f"{name}/" if is_folder else path)
        self.logger.debug("%s has %d areas.", row.id, len(areas))
        return sorted(areas)

    def held(self, ticket_id: str) -> List[str]:
        """Give the areas a ticket holds.

        Args:
            ticket_id (str): The ticket ID, as ``T5.06``.

        Returns:
            List[str]: The areas of its roadmap row, empty when it has no row or the roadmap cannot be read.
        """
        try:
            row = self.roadmap.find(ticket_id)
        except (SETicketUnknown, SETicketRoadmapUnreadable, SEInvalidRoadmapTicketRowException) as error:
            self.logger.warning("No area is known for %s: %s", ticket_id, type(error).__name__)
            return []
        return self.paths(row)
