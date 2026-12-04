from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple, cast

# First-party imports
from bootstrap_harness.layout.backend_layout import BackendLayout
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.gantt.areas.area_resolver import AreaResolver
from bootstrap_harness.reports.gantt.roadmap.roadmap_graph import RoadmapGraph
from bootstrap_harness.reports.gantt.roadmap.roadmap_paths import RoadmapPaths
from bootstrap_harness.reports.gantt.roadmap.ticket_text import TicketText
from bootstrap_harness.tickets.group.done_tickets import DoneTickets


class PilotFinder:
    """The pilot tickets of a phase: one per kind of new area, run first to meet the harness gaps (TKT-20, LV-P0-10).

    Attributes:
        AREA_KINDS (Tuple[Tuple[re.Pattern[str], str], ...]): The kind of each area, in order: the first pattern that
            matches an area names its kind.
        paths (RoadmapPaths): Where the roadmap is.
        graphs (RoadmapGraph): The ticket graph.
        done (DoneTickets): The one definition of done (TKT-23).
        resolver (AreaResolver): The areas of a ticket.
        text (TicketText): The reading of ticket IDs.
        logger (Logger): Logger instance.

    Notes:
        - The documents are no kind: every ticket writes some.
        - An area is new when no ticket of an earlier phase names it. The harness meets a new area for the first
          time there (its image, its CI job, its Compose service, its README), so its gaps show on the first ticket
          of each kind.
        - **A kind is rehearsed once a ticket of the phase with a new area of that kind is done**, as
          ``done_tickets()`` defines it (TKT-23): merged on ``origin/develop`` or its issue closed on GitHub. It then
          has no pilot left. A ticket with no ``EXPLAIN.md`` (the bootstrap tickets) or a stale local ``develop``
          never makes a done ticket a pilot again.
    """

    AREA_KINDS: ClassVar[Tuple[Tuple[re.Pattern[str], str], ...]] = (
        (re.compile(rf"^(?:{BackendLayout.SERVICE_AREA})$"), "🐳 service image"),
        (re.compile(r"^frontend/packages"), "📦 front-end package"),
        (re.compile(r"^frontend/"), "🖥️ front end"),
        (re.compile(r"^backend/models$"), "📐 shared models"),
        (re.compile(r"^backend/shared"), "🧩 shared library"),
        (re.compile(r"^infra/compose$"), "🐙 Compose"),
        (re.compile(r"^infra/helm$"), "⛵ Helm"),
        (re.compile(r"^infra/terraform$"), "🏗️ Terraform"),
        (re.compile(r"^infra/"), "🧱 infrastructure"),
        (re.compile(r"^plugins"), "🔌 plugin"),
        (re.compile(r"^sdk$"), "🧰 SDK"),
        (re.compile(r"^packs/"), "🎒 pack"),
        (re.compile(r"^tests/"), "🧪 repository tests"),
        (re.compile(r"^\.github$"), "⚙️ CI"),
        (re.compile(r"^\.claude$"), "🛠️ harness"),
    )

    def __init__(
        self,
        paths: Optional[RoadmapPaths] = None,
        graphs: Optional[RoadmapGraph] = None,
        done: Optional[DoneTickets] = None,
        resolver: Optional[AreaResolver] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the finder.

        Args:
            paths (Optional[RoadmapPaths]): Where the roadmap is. Defaults to the environment's repository.
            graphs (Optional[RoadmapGraph]): The ticket graph.
            done (Optional[DoneTickets]): The one definition of done. Defaults to a new one.
            resolver (Optional[AreaResolver]): The areas of a ticket.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.paths = paths if paths else RoadmapPaths()
        self.graphs = graphs if graphs else RoadmapGraph(self.paths)
        self.done = done if done else DoneTickets()
        self.resolver = resolver if resolver else AreaResolver(self.paths)
        self.text = TicketText()

    ############################
    # Internal Helpers Methods #
    ############################

    def _kind_of(self, area: str) -> str:
        """Return the kind of an area, or an empty string for the documents and ``*``.

        Args:
            area (str): An area, a folder of the layout.

        Returns:
            str: Its kind, such as ``🐳 service image``.
        """
        return next((name for pattern, name in self.AREA_KINDS if pattern.match(area)), "")

    def _depth(self, ticket: str, deps: Dict[str, List[str]], seen: Dict[str, int]) -> int:
        """Return how many prerequisites of the same phase come before a ticket, along its longest chain.

        Args:
            ticket (str): The ticket ID.
            deps (Dict[str, List[str]]): The prerequisites of each ticket of the phase.
            seen (Dict[str, int]): The depths already found, kept between calls.

        Returns:
            int: The depth, 0 for a ticket with no prerequisite in the phase.
        """
        self.logger.debug(
            "Returning how many prerequisites of the same phase come before a ticket, along its longest chain."
        )
        if ticket not in seen:
            seen[ticket] = 1 + max((self._depth(dep, deps, seen) for dep in deps.get(ticket, [])), default=-1)
        return seen[ticket]

    ############################
    # Publicly Exposed Methods #
    ############################

    def pilots(self, number: int) -> List[JsonTypes.Object]:
        """Return the pilot of each kind of new area of phase ``number`` not rehearsed yet.

        Args:
            number (int): The phase number.

        Returns:
            List[JsonTypes.Object]: For each kind, the ``pilot``, its new ``areas`` and the ``others`` of that kind.

        Notes:
            The pilot is the ticket of the phase with a new area of the kind and the fewest prerequisites of the
            phase before it, then the fewest areas (the narrowest rehearsal), then the lowest ID.
        """
        graph = self.graphs.load()
        raw = self.graphs.raw_tickets(graph)
        nodes = self.graphs.nodes(graph)
        known = self.resolver.known_folders(raw)
        found_areas = {ticket: self.resolver.areas(node.area, known) for ticket, node in nodes.items()}
        earlier = {area for ticket, found in found_areas.items() if self.text.key(ticket)[0] < number for area in found}
        members = sorted((ticket for ticket in nodes if self.text.key(ticket)[0] == number), key=self.text.key)
        new_areas = {
            ticket: {area for area in found_areas[ticket] - earlier if self._kind_of(area)} for ticket in members
        }
        deps = {ticket: [d for d in nodes[ticket].deps if d in members] for ticket in members}
        done = set(self.done.done_tickets(self.paths.root))
        memo: Dict[str, int] = {}
        found: List[JsonTypes.Object] = []
        for kind in sorted({self._kind_of(area) for ticket in members for area in new_areas[ticket]}):
            holders = [ticket for ticket in members if any(self._kind_of(area) == kind for area in new_areas[ticket])]
            if any(ticket in done for ticket in holders):
                continue
            pilot = min(
                holders,
                key=lambda ticket: (self._depth(ticket, deps, memo), len(found_areas[ticket]), self.text.key(ticket)),
            )
            found.append(
                {
                    "kind": kind,
                    "pilot": pilot,
                    "areas": sorted(  # type: ignore
                        {area for ticket in holders for area in new_areas[ticket] if self._kind_of(area) == kind}
                    ),
                    "others": [ticket for ticket in holders if ticket != pilot],
                }
            )
        self.logger.debug("Found %d pilots for P%d.", len(found), number)
        return found

    def pilots_text(self, number: int, found: List[JsonTypes.Object]) -> str:
        """Return the pilots as lines for a reader.

        Args:
            number (int): The phase number.
            found (List[JsonTypes.Object]): The pilots, as ``pilots`` returns them.

        Returns:
            str: One line per pilot, or the line that says none is left.
        """
        self.logger.debug("Returning the pilots as lines for a reader.")
        if not found:
            return f"no pilot left: every kind of new area of P{number} is rehearsed, start the rest of the phase."
        lines = [f"🧱 Pilots of P{number}: run them first, alone, fix the harness gaps they meet, then start the rest."]
        for item in found:
            others = cast(List[str], item["others"])
            new = cast(List[str], item["areas"])
            lines.append(
                f"{item['pilot']} · {item['kind']} · {', '.join(new)} · then {len(others)} other(s) of that kind"
            )
        return "\n".join(lines)
