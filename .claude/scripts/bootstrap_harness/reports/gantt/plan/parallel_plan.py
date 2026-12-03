from __future__ import annotations

# Standard library imports
import datetime as dt
import heapq
from logging import Logger, getLogger
from typing import Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.reports.gantt.areas.area_resolver import AreaResolver
from bootstrap_harness.reports.gantt.models.exceptions import SERoadmapMismatchError
from bootstrap_harness.reports.gantt.roadmap.git_history import GitHistory
from bootstrap_harness.reports.gantt.roadmap.roadmap_graph import RoadmapGraph
from bootstrap_harness.reports.gantt.roadmap.roadmap_pages import RoadmapPages
from bootstrap_harness.reports.gantt.roadmap.roadmap_paths import RoadmapPaths
from bootstrap_harness.reports.gantt.roadmap.ticket_text import TicketText


class ParallelPlan:
    """The ticket graph and its schedule per scenario: which tickets can run together, and when.

    Attributes:
        paths (RoadmapPaths): Where the roadmap is.
        text (TicketText): The reading of ticket IDs.
        graph (JsonTypes.Object): The ticket graph, as its JSON holds it.
        phases (List[Dict[str, str]]): The phases of the roadmap.
        index (Dict[int, int]): The position of each phase number in ``phases``.
        rows (Dict[str, Dict[str, str]]): Each ticket's phase, sprint and title.
        done (Set[str]): The tickets merged on develop.
        as_of (dt.date): The day of the last merged ticket, where the schedule starts.
        agent_minutes (float): The mean agent minutes of the merged tickets.
        tokens (float): The mean millions of tokens of the merged tickets.
        external_items (Dict[str, List[List[str]]]): The external items by group.
        field (List[str]): The tickets that only exist once an external item has happened.
        soft (List[str]): The software tickets left to build.
        deps (Dict[str, List[str]]): The software tickets each software ticket needs.
        size (Dict[str, str]): The size of each ticket.
        areas (Dict[str, Set[str]]): The areas of each ticket.
        agent (Dict[str, float]): The agent hours of each size.
        human (Dict[str, float]): The review hours of each size.
        per_day (float): The working hours of one day.
        lanes (List[Tuple[str, int, float]]): The scenarios: name, lanes and review factor.
        after (Dict[str, List[str]]): The software tickets that need each software ticket.
        rank (Dict[str, float]): The hours of work from each ticket to the end of its chain.
        critical (List[str]): The critical path.
        wave (Dict[str, int]): The wave of each software ticket.
        calendar (List[str]): The working days from ``as_of``.
        runs (Dict[str, Dict[str, Dict[str, float]]]): The start and merge hour of every ticket, by scenario.
        unlocked (Dict[str, Dict[str, float]]): The same on 6 lanes with no area lock.
        road (Optional[JsonTypes.Object]): The roadmap's own span, from the phases' dates.
        logger (Logger): Logger instance.

    Notes:
        - Each scenario runs K lanes: a ticket starts when every ticket it needs is merged and no open ticket shares
          one of its areas, holds its lane until it is merged, and one person approves and reviews the tickets one
          after another. The ticket with the most work after it goes first.
        - The schedule starts on the day of the last merged ticket.
    """

    def __init__(self, paths: Optional[RoadmapPaths] = None, logger: Optional[Logger] = None) -> None:
        """Read the roadmap and schedule every scenario.

        Args:
            paths (Optional[RoadmapPaths]): Where the roadmap is. Defaults to the environment's repository.
            logger (Optional[Logger]): Logger instance.

        Raises:
            SERoadmapMismatchError: When the ticket graph and the phase pages name different tickets.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.paths = paths if paths else RoadmapPaths()
        self.text = TicketText()
        pages = RoadmapPages(self.paths, self.text)
        graphs = RoadmapGraph(self.paths, pages)
        history = GitHistory(self.paths)
        self.graph = graphs.load()
        self.phases = pages.phases()
        self.index = {int(p["number"]): i for i, p in enumerate(self.phases)}
        self.rows = pages.roadmap_rows()
        self.done, self.as_of = history.merged()
        self.agent_minutes, self.tokens = history.measured(self.done)
        nodes = graphs.nodes(self.graph)
        missing = sorted(set(self.rows) ^ set(nodes), key=self.text.key)
        if missing:
            self.logger.error("The graph and the phase pages differ on %d tickets.", len(missing))
            raise SERoadmapMismatchError(f"ticket-graph.json and the phase pages differ on: {', '.join(missing)}")
        self.external_items = graphs.external_items(self.graph)
        self.field = [t for t in nodes if nodes[t].field is not None and t not in self.done]
        self.soft = [t for t in nodes if t not in self.done and t not in self.field]
        self.deps = {t: [d for d in nodes[t].deps if d in self.soft] for t in self.soft}
        self.size = {t: nodes[t].size for t in nodes}
        resolver = AreaResolver(self.paths)
        known = resolver.known_folders(graphs.raw_tickets(self.graph))
        self.areas = {t: resolver.areas(nodes[t].area, known) for t in nodes}
        hours = graphs.hours(self.graph)
        self.agent, self.human, self.per_day = hours.agent, hours.human, hours.per_day
        self.lanes = graphs.lanes(self.graph)
        self.after: Dict[str, List[str]] = {t: [] for t in self.soft}
        for ticket in self.soft:
            for dep in self.deps[ticket]:
                self.after[dep].append(ticket)
        self.rank: Dict[str, float] = {}
        for ticket in sorted(self.soft, key=self.text.key, reverse=True):
            self._rank_of(ticket)
        self.critical = self._critical_path()
        self.wave: Dict[str, int] = {}
        for ticket in sorted(self.soft, key=self.text.key):
            self._wave_of(ticket)
        self.calendar = self._working_days(400)
        self.runs = {name: self._simulate(lanes, factor) for name, lanes, factor in self.lanes}
        self.unlocked = self._simulate(6, 1.0, lock=False)
        self.road = pages.roadmap_span(self.phases)
        self.nodes = nodes
        self.logger.debug("Scheduled %d software tickets on %d scenarios.", len(self.soft), len(self.runs))

    ############################
    # Internal Helpers Methods #
    ############################

    def _rank_of(self, ticket: str) -> float:
        """Return the hours of work from a ticket to the end of its longest chain, and keep them.

        Args:
            ticket (str): A software ticket.

        Returns:
            float: Its own agent and review hours plus the largest rank of the tickets after it.
        """
        self.logger.debug("Returning the hours of work from a ticket to the end of its longest chain, and keep them.")
        if ticket not in self.rank:
            own = self.agent[self.size[ticket]] + self.human[self.size[ticket]]
            self.rank[ticket] = own + max([self._rank_of(t) for t in self.after[ticket]], default=0.0)
        return self.rank[ticket]

    def _wave_of(self, ticket: str) -> int:
        """Return a ticket's wave, one more than the latest wave of the tickets it needs, and keep it.

        Args:
            ticket (str): A software ticket.

        Returns:
            int: Its wave, from 1.
        """
        self.logger.debug(
            "Returning a ticket's wave, one more than the latest wave of the tickets it needs, and keep it."
        )
        if ticket not in self.wave:
            self.wave[ticket] = 1 + max([self._wave_of(d) for d in self.deps[ticket]], default=0)
        return self.wave[ticket]

    def _critical_path(self) -> List[str]:
        """Return the longest chain of tickets, from the one with the most work after it.

        Returns:
            List[str]: The tickets of the chain, in order.
        """
        self.logger.debug("Returning the longest chain of tickets, from the one with the most work after it.")
        path = [max(self.soft, key=lambda t: (self.rank[t], -self.text.key(t)[0]))]
        while self.after[path[-1]]:
            path.append(max(self.after[path[-1]], key=lambda t: self.rank[t]))
        return path

    def _order(self, ticket: str) -> Tuple[float, int, Tuple[int, int]]:
        """Return the sort key of a ticket: the most work after it first, then the phase, then the number.

        Args:
            ticket (str): A software ticket.

        Returns:
            Tuple[float, int, Tuple[int, int]]: The key.
        """
        return (-self.rank[ticket], self.text.key(ticket)[0], self.text.key(ticket))

    def _simulate(self, lanes: int, factor: float, lock: bool = True) -> Dict[str, Dict[str, float]]:
        """Return the start and merge hour of every ticket on ``lanes`` lanes, review time times ``factor``.

        Args:
            lanes (int): How many tickets run at once.
            factor (float): The factor of the review time.
            lock (bool): Whether two open tickets may not share an area.

        Returns:
            Dict[str, Dict[str, float]]: The ``start`` and the ``end`` hour of each ticket.
        """
        self.logger.debug(
            "Returning the start and merge hour of every ticket on ``lanes`` lanes, review time times ``factor``."
        )
        now = 0.0
        running: List[Tuple[float, Tuple[int, int], str]] = []
        waiting: List[str] = []
        review: Optional[Tuple[float, str]] = None
        start: Dict[str, float] = {}
        end: Dict[str, float] = {}
        open_: Set[str] = set()
        pending = sorted(self.soft, key=self._order)
        while len(end) < len(self.soft):
            locked: Set[str] = set().union(*[self.areas[t] for t in open_]) if open_ else set()
            for ticket in [t for t in pending if all(d in end for d in self.deps[t])]:
                if len(open_) >= lanes:
                    break
                mine = self.areas[ticket]
                if lock and ("*" in locked or (locked and "*" in mine) or mine & locked):
                    continue
                start[ticket] = now
                open_.add(ticket)
                locked |= mine
                pending.remove(ticket)
                heapq.heappush(running, (now + self.agent[self.size[ticket]], self.text.key(ticket), ticket))
            if review is None and waiting:
                waiting.sort(key=self._order)
                ticket = waiting.pop(0)
                review = (now + self.human[self.size[ticket]] * factor, ticket)
            now = min(([running[0][0]] if running else []) + ([review[0]] if review else []))
            while running and running[0][0] <= now + 1e-9:
                waiting.append(heapq.heappop(running)[2])
            if review and review[0] <= now + 1e-9:
                end[review[1]] = now
                open_.discard(review[1])
                review = None
        return {"start": start, "end": end}

    def _working_days(self, count: int) -> List[str]:
        """Return the next working days, Monday to Friday, from the day the schedule starts.

        Args:
            count (int): How many days.

        Returns:
            List[str]: The days as ISO dates.
        """
        self.logger.debug("Returning the next working days, Monday to Friday, from the day the schedule starts.")
        days: List[str] = []
        day = self.as_of
        while len(days) < count:
            if day.weekday() < 5:
                days.append(day.isoformat())
            day += dt.timedelta(days=1)
        return days

    ############################
    # Publicly Exposed Methods #
    ############################

    def date(self, hours: float) -> str:
        """Return the working day an hour of the schedule falls on.

        Args:
            hours (float): The hour, counted from the start of the schedule.

        Returns:
            str: The day as an ISO date, the last of the calendar at most.
        """
        return self.calendar[min(len(self.calendar) - 1, int(hours / self.per_day + 1e-6))]

    def end(self, scenario: str) -> float:
        """Return the hour the last ticket of a scenario is merged.

        Args:
            scenario (str): The scenario's name.

        Returns:
            float: The hour.
        """
        return max(self.runs[scenario]["end"].values())

    def busy(self, scenario: str) -> float:
        """Return the share of the schedule the person spends reviewing in a scenario.

        Args:
            scenario (str): The scenario's name.

        Returns:
            float: The review hours of every software ticket over the length of the schedule.
        """
        self.logger.debug("Returning the share of the schedule the person spends reviewing in a scenario.")
        factor = next(f for n, _, f in self.lanes if n == scenario)
        return sum(self.human[self.size[t]] * factor for t in self.soft) / self.end(scenario)

    def waiting_on(self, item: str) -> List[str]:
        """Return the software tickets whose acceptance waits for an external item.

        Args:
            item (str): The external item's ID.

        Returns:
            List[str]: The tickets, in ID order.
        """
        return [t for t in sorted(self.nodes, key=self.text.key) if item in self.nodes[t].external and t in self.soft]

    def phase_titles(self) -> List[str]:
        """Return the title of each phase, with its ID.

        Returns:
            List[str]: ``P0 Foundations`` and so on.
        """
        return [f"{p['id']} {p['name']}" for p in self.phases]
