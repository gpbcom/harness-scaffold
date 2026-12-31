from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Set

# First-party imports
from bootstrap_harness.tickets.start.ticket_graph_file import TicketGraphFile


class TicketAreas:
    """The areas the ticket graph gives a ticket, and whether a file lies inside them.

    Attributes:
        EVERY (str): The area that stands for every folder.
        graph (TicketGraphFile): Reads the ticket graph.
        logger (Logger): Logger instance.

    Notes:
        A tree with no ticket graph, or a ticket the graph gives no area, has every folder as its area, as for the
        start rule's lock.
    """

    EVERY: ClassVar[str] = "*"

    def __init__(self, graph: Optional[TicketGraphFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the areas.

        Args:
            graph (Optional[TicketGraphFile]): Reads the ticket graph. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.graph = graph if graph else TicketGraphFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def areas(self, root: Path, ticket: str) -> Set[str]:
        """Return the areas of a ticket.

        Args:
            root (Path): The tree that holds the ticket graph.
            ticket (str): The ticket ID.

        Returns:
            Set[str]: Its folders and files, or ``{"*"}``.
        """
        try:
            found = self.graph.area_of(self.graph.graph(root), ticket)
        except (OSError, ValueError, KeyError) as error:
            self.logger.debug("No ticket graph to read the areas of %s: %s.", ticket, type(error).__name__)
            found = {self.EVERY}
        return found

    def holds(self, areas: Set[str], name: str) -> bool:
        """Tell whether a file lies inside the areas.

        Args:
            areas (Set[str]): The areas of a ticket.
            name (str): The file, relative to the tree.

        Returns:
            bool: ``True`` when an area is the file, or a folder above it.
        """
        return self.EVERY in areas or any(
            name == area.rstrip("/") or name.startswith(area.rstrip("/") + "/") for area in areas
        )
