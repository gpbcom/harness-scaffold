from __future__ import annotations

# Standard library imports
import re
from graphlib import CycleError, TopologicalSorter
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.merge.merge import MergedTickets
from hscaffold.model.module.ticket.schedule.pilot.pilot import Pilot
from hscaffold.model.module.ticket.schedule.setting.setting import GanttSettings
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.ticket.schedule.area.area import TicketAreas
from hscaffold.module.ticket.schedule.exception import (
    SETicketSchedulePhaseError,
    SETicketScheduleRoadmapError,
)


class PilotFinder:
    """The pilot tickets of a phase: one per kind of new area, run first to meet the harness gaps (REQ-T04-12).

    Attributes:
        PHASE_PATTERN (ClassVar[str]): The shape of a phase, as ``P0``.
        settings (GanttSettings): The settings of the plan, with the kinds of area.
        areas (TicketAreas): The reader of the areas of a ticket.
        icons (DocumentIcons): The document icon list, which gives the icon of the heading.
        logger (Logger): Logger instance.

    Notes:
        - An area is new when no ticket of an earlier phase names it.
        - A kind is rehearsed once one of its holders is merged, and then has no pilot.
    """

    PHASE_PATTERN: ClassVar[str] = r"^P\d+$"

    def __init__(
        self, settings: GanttSettings, areas: Optional[TicketAreas] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the finder.

        Args:
            settings (GanttSettings): The settings of the plan.
            areas (Optional[TicketAreas]): The reader of areas, a new one when ``None``.
            logger (Optional[Logger]): Logger instance.
        """
        self.settings = settings
        self.areas = areas if areas else TicketAreas()
        self.icons = DocumentIcons()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _key(self, ticket: str) -> Tuple[int, ...]:
        """Give the ID order of a ticket.

        Args:
            ticket (str): The ticket ID, as ``T0.01``.

        Returns:
            Tuple[int, ...]: The phase number and the ticket number.
        """
        return tuple(int(part) for part in ticket[1:].split("."))

    def _number(self, phase: str, graph: TicketGraph) -> int:
        """Give the number of a phase that names tickets of the graph.

        Args:
            phase (str): The phase, as ``P0``.
            graph (TicketGraph): The ticket graph.

        Returns:
            int: The phase number.

        Raises:
            SETicketSchedulePhaseError: When the phase is not written ``P<n>`` or names no ticket of the graph.
        """
        if not re.fullmatch(self.PHASE_PATTERN, phase, re.ASCII):
            self.logger.error("The phase is not written as P and a number.")
            raise SETicketSchedulePhaseError(
                "The phase is not written as P and a number.",
                "Write the phase as P5, for example.",
            )
        number = int(phase[1:])
        if not any(self._key(ticket.id)[0] == number for ticket in graph.tickets):
            self.logger.error("The ticket graph holds no ticket of %s.", phase)
            raise SETicketSchedulePhaseError(
                f"The ticket graph holds no ticket of {phase}.",
                "Check the phase against the ticket graph.",
            )
        self.logger.debug("Checked the phase %s.", phase)
        return number

    def _depths(self, members: List[str], graph: TicketGraph) -> Dict[str, int]:
        """Give the length of the longest chain of prerequisites of each ticket inside its phase.

        Args:
            members (List[str]): The tickets of the phase.
            graph (TicketGraph): The ticket graph.

        Returns:
            Dict[str, int]: The depth of each ticket, 0 with no prerequisite in the phase.

        Raises:
            SETicketScheduleRoadmapError: When the prerequisites of the phase form a cycle.
        """
        inside = set(members)
        needs = {node.id: node.deps for node in graph.tickets}
        deps = {ticket: [dep for dep in needs[ticket] if dep in inside] for ticket in members}
        try:
            order = list(TopologicalSorter(deps).static_order())
        except CycleError as error:
            self.logger.error("The prerequisites of the phase form a cycle.")
            raise SETicketScheduleRoadmapError(
                "The prerequisites of the phase form a cycle.",
                "Correct the deps of the ticket graph.",
            ) from error
        depths: Dict[str, int] = {}
        for ticket in order:
            depths[ticket] = 1 + max((depths[dep] for dep in deps[ticket]), default=-1)
        self.logger.debug("Measured the depth of %d tickets.", len(depths))
        return depths

    ############################
    # Publicly Exposed Methods #
    ############################

    def pilots(self, phase: str, graph: TicketGraph, merged: MergedTickets) -> List[Pilot]:
        """Find the pilot of each kind of new area of a phase that is not rehearsed yet.

        Args:
            phase (str): The phase, as ``P0``.
            graph (TicketGraph): The ticket graph.
            merged (MergedTickets): The merged tickets.

        Returns:
            List[Pilot]: One pilot per kind, in the order of the kind IDs.

        Raises:
            SETicketSchedulePhaseError: When the phase is not written ``P<n>`` or names no ticket of the graph.
            SETicketScheduleRoadmapError: When the prerequisites of the phase form a cycle.

        Notes:
            The pilot is the holder with the shortest chain of prerequisites in the phase, then the fewest areas,
            then the lowest ID.
        """
        number = self._number(phase, graph)
        named = {node.id: self.areas.areas(node.area) for node in graph.tickets}
        earlier = {area for ticket, found in named.items() if self._key(ticket)[0] < number for area in found}
        members = sorted((ticket for ticket in named if self._key(ticket)[0] == number), key=self._key)
        labels: Dict[str, str] = {}
        new: Dict[str, Dict[str, Set[str]]] = {}
        for ticket in members:
            for area in named[ticket]:
                kind = None if area in earlier else self.areas.kind(area, self.settings.area_kinds)
                if kind is None:
                    continue
                labels.setdefault(kind.kind, kind.label)
                new.setdefault(kind.kind, {}).setdefault(ticket, set()).add(area)
        depths = self._depths(members, graph)
        done = set(merged.tickets)
        found: List[Pilot] = []
        for kind_id in sorted(new):
            holders = list(new[kind_id])
            if done.intersection(holders):
                self.logger.debug("The kind %s is rehearsed already.", kind_id)
                continue
            pilot = min(holders, key=lambda ticket: (depths[ticket], len(named[ticket]), self._key(ticket)))
            found.append(
                Pilot(
                    kind=kind_id,
                    label=labels[kind_id],
                    pilot=pilot,
                    areas=sorted(set().union(*new[kind_id].values())),
                    others=[ticket for ticket in holders if ticket != pilot],
                )
            )
        self.logger.info("Found %d pilots of %s.", len(found), phase)
        return found

    def text(self, phase: str, pilots: List[Pilot]) -> str:
        """Write the pilots of a phase as lines for a reader.

        Args:
            phase (str): The phase, as ``P0``.
            pilots (List[Pilot]): The pilots, as ``pilots`` returns them.

        Returns:
            str: A heading and one line per pilot, or the line that says none is left.
        """
        if not pilots:
            self.logger.debug("No pilot is left in %s.", phase)
            return f"no pilot left: every kind of new area of {phase} is rehearsed, start the rest of the phase."
        lines = [
            f"{self.icons.icon('template')} Pilots of {phase}: "
            "run them first, alone, fix the harness gaps they meet, then start the rest."
        ]
        lines.extend(
            f"{found.pilot} · {found.label} · {', '.join(found.areas)} · then {len(found.others)} other(s) of that kind"
            for found in pilots
        )
        self.logger.debug("Wrote %d pilots of %s.", len(pilots), phase)
        return "\n".join(lines)
