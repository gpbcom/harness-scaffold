from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Tuple

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.schedule.entry.hour.hour import HourEntry
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.merge.merge import MergedTickets
from hscaffold.model.module.ticket.schedule.plan.plan import RoadmapPlan
from hscaffold.model.module.ticket.schedule.scenario.scenario import GraphScenario
from hscaffold.model.module.ticket.schedule.setting.setting import GanttSettings
from hscaffold.module.ticket.schedule.area.area import TicketAreas
from hscaffold.module.ticket.schedule.day.day import WorkingDays
from hscaffold.module.ticket.schedule.exception import SETicketScheduleRoadmapError
from hscaffold.module.ticket.schedule.lane.lane import LaneSchedule


class ParallelPlanBuilder:
    """The builder of the roadmap's parallel plan: which tickets can run together, and when (REQ-T04-12).

    Attributes:
        settings (GanttSettings): The settings of the schedule.
        areas (TicketAreas): The reading of the tickets' areas.
        lanes (LaneSchedule): The simulation of the lanes.
        days (WorkingDays): The calendar of working days.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        settings: GanttSettings,
        areas: Optional[TicketAreas] = None,
        lanes: Optional[LaneSchedule] = None,
        days: Optional[WorkingDays] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the builder.

        Args:
            settings (GanttSettings): The settings of the schedule.
            areas (Optional[TicketAreas]): The reading of the tickets' areas.
            lanes (Optional[LaneSchedule]): The simulation of the lanes.
            days (Optional[WorkingDays]): The calendar of working days.
            logger (Optional[Logger]): Logger instance.
        """
        self.settings = settings
        self.areas = areas if areas else TicketAreas()
        self.lanes = lanes if lanes else LaneSchedule(self.areas)
        self.days = days if days else WorkingDays()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _id_key(self, ticket: str) -> Tuple[int, int]:
        """Return the sort key of a ticket ID, ``T<phase>.<nn>``.

        Args:
            ticket (str): The ID.

        Returns:
            Tuple[int, int]: The phase number and the ticket number.
        """
        phase, number = ticket[1:].split(".")
        self.logger.debug("Ticket %s is number %s of phase %s.", ticket, number, phase)
        return int(phase), int(number)

    def _check_ids(self, graph: TicketGraph, rows: List[RoadmapTicketRow]) -> None:
        """Refuse a graph and phase pages that name different tickets.

        Args:
            graph (TicketGraph): The ticket graph.
            rows (List[RoadmapTicketRow]): The rows of the phase pages.

        Raises:
            SETicketScheduleRoadmapError: When the two name different tickets.
        """
        differing = sorted({node.id for node in graph.tickets} ^ {row.id for row in rows}, key=self._id_key)
        self.logger.debug("The graph and the phase pages differ on %d tickets.", len(differing))
        if differing:
            self.logger.error("The graph and the phase pages differ on %d tickets.", len(differing))
            raise SETicketScheduleRoadmapError(
                f"ticket-graph.json and the phase pages differ on: {', '.join(differing)}.",
                "Name the same tickets in the ticket graph and in the phase pages.",
            )

    def _order(self, software: List[str], deps: Dict[str, List[str]]) -> List[str]:
        """Return the tickets with each one after every ticket it needs.

        Args:
            software (List[str]): The tickets to schedule.
            deps (Dict[str, List[str]]): The scheduled tickets each ticket needs.

        Returns:
            List[str]: The tickets in an order their prerequisites allow.

        Raises:
            SETicketScheduleRoadmapError: When tickets need each other in a cycle.
        """
        ordered: Dict[str, None] = {}
        left = list(software)
        while left:
            ready = [ticket for ticket in left if all(dep in ordered for dep in deps[ticket])]
            if not ready:
                blocked = ", ".join(sorted(left, key=self._id_key))
                self.logger.error("A cycle of prerequisites blocks %d tickets.", len(left))
                raise SETicketScheduleRoadmapError(
                    f"ticket-graph.json holds a cycle of prerequisites that blocks: {blocked}.",
                    "Remove the cycle from the prerequisites of the ticket graph.",
                )
            ordered.update(dict.fromkeys(ready))
            left = [ticket for ticket in left if ticket not in ordered]
        self.logger.debug("Ordered %d tickets by their prerequisites.", len(ordered))
        return list(ordered)

    def _ranks(self, graph: TicketGraph, ordered: List[str], after: Dict[str, List[str]]) -> Dict[str, float]:
        """Return the hours of work from each ticket to the end of its longest chain.

        Args:
            graph (TicketGraph): The ticket graph.
            ordered (List[str]): The tickets, each after every ticket it needs.
            after (Dict[str, List[str]]): The tickets that need each ticket.

        Returns:
            Dict[str, float]: Its agent and review hours plus the largest rank of the tickets after it, by ticket.
        """
        sizes = {node.id: node.size for node in graph.tickets}
        agent_h = {entry.key: entry.hours_h for entry in graph.hours.agent}
        human_h = {entry.key: entry.hours_h for entry in graph.hours.human}
        ranks: Dict[str, float] = {}
        for ticket in reversed(ordered):
            size = sizes[ticket]
            own = agent_h[size] + human_h[size]
            ranks[ticket] = own + max((ranks[later] for later in after[ticket]), default=0.0)
        self.logger.debug("Ranked %d tickets.", len(ranks))
        return ranks

    def _critical(self, software: List[str], after: Dict[str, List[str]]) -> List[str]:
        """Return the critical path, from the ticket with the most work after it.

        Args:
            software (List[str]): The tickets in priority order.
            after (Dict[str, List[str]]): The tickets that need each ticket.

        Returns:
            List[str]: The tickets of the chain, in order.
        """
        path = software[:1]
        while path and after[path[-1]]:
            path.append(min(after[path[-1]], key=software.index))
        self.logger.debug("The critical path holds %d tickets.", len(path))
        return path

    def _phases(self, rows: List[RoadmapTicketRow]) -> List[str]:
        """Return the title of each phase, in phase order.

        Args:
            rows (List[RoadmapTicketRow]): The rows in ID order.

        Returns:
            List[str]: ``P0 Foundations`` and so on.
        """
        titles = {self._id_key(row.id)[0]: row.phase_title.replace(":", "", 1) for row in rows}
        self.logger.debug("Titled %d phases.", len(titles))
        return list(titles.values())

    ############################
    # Publicly Exposed Methods #
    ############################

    def schedule(self, graph: TicketGraph, rows: List[RoadmapTicketRow], merged: MergedTickets) -> RoadmapPlan:
        """Return the parallel plan of the tickets left to build, in every scenario of the graph.

        Args:
            graph (TicketGraph): The ticket graph.
            rows (List[RoadmapTicketRow]): The rows of the phase pages.
            merged (MergedTickets): The merged tickets and the day of the last one.

        Returns:
            RoadmapPlan: The plan, starting on the day of the last merged ticket.

        Raises:
            SETicketScheduleRoadmapError: When the graph and the phase pages name different tickets, or the
                prerequisites of the tickets left to build form a cycle.
        """
        self._check_ids(graph, rows)
        nodes = {node.id: node for node in graph.tickets}
        tickets = sorted(nodes, key=self._id_key)
        done = [ticket for ticket in tickets if ticket in set(merged.tickets)]
        field = [ticket for ticket in tickets if ticket not in done and nodes[ticket].field is not None]
        left = [ticket for ticket in tickets if ticket not in done and ticket not in field]
        deps = {ticket: [dep for dep in nodes[ticket].deps if dep in left] for ticket in left}
        after = {ticket: [later for later in left if ticket in deps[later]] for ticket in left}
        ordered = self._order(left, deps)
        ranks = self._ranks(graph, ordered, after)
        software = sorted(left, key=lambda ticket: (-ranks[ticket], self._id_key(ticket)))
        waves: Dict[str, int] = {}
        for ticket in ordered:
            waves[ticket] = 1 + max((waves[dep] for dep in deps[ticket]), default=0)
        areas = {ticket: self.areas.areas(nodes[ticket].area) for ticket in tickets}
        size_agent_h = {entry.key: entry.hours_h for entry in graph.hours.agent}
        size_human_h = {entry.key: entry.hours_h for entry in graph.hours.human}
        agent_h = {ticket: size_agent_h[nodes[ticket].size] for ticket in software}
        review_h = {ticket: size_human_h[nodes[ticket].size] for ticket in software}
        unlocked = GraphScenario(name="unlocked", lanes=self.settings.unlocked_lanes, review_factor=1.0)
        ordered_rows = sorted(rows, key=lambda row: self._id_key(row.id))
        plan = RoadmapPlan(
            as_of=merged.as_of,
            graph=graph,
            rows=ordered_rows,
            phases=self._phases(ordered_rows),
            merged=done,
            software=software,
            field=field,
            critical=self._critical(software, after),
            areas=[ListEntry(key=ticket, values=found) for ticket, found in areas.items()],
            ranks_h=[HourEntry(key=ticket, hours_h=rank) for ticket, rank in ranks.items()],
            waves=[CountEntry(key=ticket, count=wave) for ticket, wave in waves.items()],
            schedules=[
                self.lanes.simulate(software, deps, areas, agent_h, review_h, scenario) for scenario in graph.lanes
            ],
            unlocked=self.lanes.simulate(software, deps, areas, agent_h, review_h, unlocked, lock=False),
            calendar=self.days.days(merged.as_of, self.settings.calendar_days),
        )
        self.logger.info("Scheduled %d tickets on %d scenarios.", len(software), len(plan.schedules))
        return plan
