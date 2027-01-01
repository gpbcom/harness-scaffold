from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Tuple

# First-party imports
from hscaffold.model.module.ticket.schedule.entry.hour.hour import HourEntry
from hscaffold.model.module.ticket.schedule.scenario.scenario import GraphScenario
from hscaffold.model.module.ticket.schedule.timeline.timeline import ScenarioSchedule
from hscaffold.module.ticket.schedule.area.area import TicketAreas


class LaneSchedule:
    """The simulation of the tickets on parallel lanes, with one person reviewing them (REQ-T04-12).

    Attributes:
        areas (TicketAreas): The comparison of the tickets' areas.
        logger (Logger): Logger instance.
    """

    def __init__(self, areas: Optional[TicketAreas] = None, logger: Optional[Logger] = None) -> None:
        """Create the simulation.

        Args:
            areas (Optional[TicketAreas]): The comparison of the tickets' areas.
            logger (Optional[Logger]): Logger instance.
        """
        self.areas = areas if areas else TicketAreas()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def simulate(
        self,
        software: List[str],
        deps: Dict[str, List[str]],
        areas: Dict[str, List[str]],
        agent_h: Dict[str, float],
        review_h: Dict[str, float],
        scenario: GraphScenario,
        lock: bool = True,
    ) -> ScenarioSchedule:
        """Return the start and merge hour of every ticket in one scenario.

        Args:
            software (List[str]): The tickets to schedule, the first of highest priority.
            deps (Dict[str, List[str]]): The scheduled tickets each ticket needs, without a cycle.
            areas (Dict[str, List[str]]): The areas of each ticket.
            agent_h (Dict[str, float]): The agent hours of each ticket.
            review_h (Dict[str, float]): The review hours of each ticket.
            scenario (GraphScenario): The number of lanes, at least one, and the factor of the review time.
            lock (bool): Whether two open tickets may not share an area.

        Returns:
            ScenarioSchedule: The schedule of the scenario.

        Notes:
            A ticket stays open, holding its lane and its areas, until its review ends.
        """
        priority = {ticket: position for position, ticket in enumerate(software)}
        pending = list(software)
        opened: List[str] = []
        working: Dict[str, float] = {}
        waiting: List[str] = []
        review: Optional[Tuple[str, float]] = None
        starts: Dict[str, float] = {}
        ends: Dict[str, float] = {}
        now = 0.0
        while len(ends) < len(software):
            for ticket in list(pending):
                if len(opened) >= scenario.lanes:
                    break
                if not all(dep in ends for dep in deps[ticket]):
                    continue
                if lock and any(self.areas.overlap(areas[ticket], areas[other]) for other in opened):
                    continue
                pending.remove(ticket)
                opened.append(ticket)
                starts[ticket] = now
                working[ticket] = now + agent_h[ticket]
            if review is None and waiting:
                chosen = min(waiting, key=priority.__getitem__)
                waiting.remove(chosen)
                review = (chosen, now + review_h[chosen] * scenario.review_factor)
            now = min(list(working.values()) + ([review[1]] if review else []))
            for ticket in [ticket for ticket, end in working.items() if end <= now + 1e-9]:
                del working[ticket]
                waiting.append(ticket)
            if review and review[1] <= now + 1e-9:
                ends[review[0]] = now
                opened.remove(review[0])
                review = None
        self.logger.debug("Scenario %s ends %d tickets at hour %.2f.", scenario.name, len(ends), now)
        return ScenarioSchedule(
            name=scenario.name,
            lanes=scenario.lanes,
            review_factor=scenario.review_factor,
            starts_h=[HourEntry(key=ticket, hours_h=hour) for ticket, hour in starts.items()],
            ends_h=[HourEntry(key=ticket, hours_h=hour) for ticket, hour in ends.items()],
        )
