from __future__ import annotations

# Standard library imports
import json
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.gantt.areas.area_resolver import AreaResolver


class TicketGraphFile:
    """The ticket graph of the roadmap, ``ticket-graph.json``: each ticket's prerequisites, areas and field entry.

    Attributes:
        GRAPH_ENV (str): The variable that names another graph, for tests.
        GRAPH (Path): The graph, from the main checkout.
        areas (AreaResolver): Reads the areas a ticket changes.
        logger (Logger): Logger instance.
    """

    GRAPH_ENV: ClassVar[str] = "HS_TICKET_GRAPH"
    GRAPH: ClassVar[Path] = Path("docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json")

    def __init__(self, areas: Optional[AreaResolver] = None, logger: Optional[Logger] = None) -> None:
        """Create the access to the graph.

        Args:
            areas (Optional[AreaResolver]): Reads the areas. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.areas = areas if areas else AreaResolver()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def graph(self, main: Path) -> Dict[str, JsonTypes.Object]:
        """Return the tickets of the ticket graph, read from ``HS_TICKET_GRAPH`` when it is set.

        Args:
            main (Path): The main checkout.

        Returns:
            Dict[str, JsonTypes.Object]: Each ticket's entry, by ID.
        """
        self.logger.debug("Graph: main %s.", main)
        path = Path(os.environ.get(self.GRAPH_ENV, str(main / self.GRAPH)))
        tickets: Dict[str, JsonTypes.Object] = json.loads(path.read_text(encoding="utf-8"))["tickets"]
        return tickets

    def area_of(self, tickets: Dict[str, JsonTypes.Object], ticket: str) -> Set[str]:
        """Return the areas a ticket of the graph changes, the graph's own services and front ends known by name.

        Args:
            tickets (Dict[str, JsonTypes.Object]): The tickets of the graph.
            ticket (str): The ticket ID.

        Returns:
            Set[str]: Its areas, ``*`` for every area.

        Notes:
            An area written as a list of paths is locked as written, no wider (D48, ``AreaResolver.precise_areas``).
        """
        return self.areas.precise_areas(str(tickets.get(ticket, {}).get("area", "")), self.areas.known_folders(tickets))

    def deps_of(self, tickets: Dict[str, JsonTypes.Object], ticket: str) -> List[str]:
        """Return the prerequisites of a ticket of the graph.

        Args:
            tickets (Dict[str, JsonTypes.Object]): The tickets of the graph.
            ticket (str): The ticket ID.

        Returns:
            List[str]: Its prerequisites, none for a ticket the graph does not hold.
        """
        self.logger.debug("Deps of: %d tickets, ticket %s.", len(tickets), ticket)
        deps = tickets.get(ticket, {}).get("deps", [])
        return [str(dep) for dep in deps] if isinstance(deps, list) else []
