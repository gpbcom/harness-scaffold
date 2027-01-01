from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, Iterable, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.schedule.node.node import GraphTicket
from hscaffold.model.module.ticket.schedule.plan.plan import RoadmapPlan
from hscaffold.model.module.ticket.schedule.timeline.timeline import ScenarioSchedule
from hscaffold.module.ticket.schedule.day.day import WorkingDays


class GanttChart:
    """The interactive Gantt chart of a parallel plan, and the figures of its scenarios (REQ-T04-12).

    Attributes:
        TEMPLATE (ClassVar[str]): The chart template, relative to ``conf/templates/``.
        DATA_TOKEN (ClassVar[str]): The token of the template the plan's data replaces.
        days (WorkingDays): The calendar of working days.
        template (Optional[str]): The template text, the shipped one when ``None``.
        logger (Logger): Logger instance.

    Notes:
        - **The same plan gives the same text**, nothing depends on the clock.
    """

    TEMPLATE: ClassVar[str] = "ticket/schedule/chart.html"
    DATA_TOKEN: ClassVar[str] = "__DATA__"

    def __init__(
        self, days: Optional[WorkingDays] = None, template: Optional[str] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the chart.

        Args:
            days (Optional[WorkingDays]): The calendar of working days.
            template (Optional[str]): The template text, the shipped one when ``None``.
            logger (Optional[Logger]): Logger instance.
        """
        self.days = days if days else WorkingDays()
        self.template = template
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _id_key(self, ident: str) -> Tuple[int, int]:
        """Return the sort key of a ticket ID, ``T<phase>.<nn>``.

        Args:
            ident (str): The ID.

        Returns:
            Tuple[int, int]: The phase number and the ticket number.
        """
        phase, number = ident[1:].split(".")
        self.logger.debug("Ticket %s is number %s of phase %s.", ident, number, phase)
        return int(phase), int(number)

    def _text(self) -> str:
        """Return the template of the chart.

        Returns:
            str: The template given, else the shipped one.
        """
        if self.template is not None:
            return self.template
        path = AppConfigFile().templates().joinpath(*self.TEMPLATE.split("/"))
        self.logger.debug("Reading the template %s.", path)
        return path.read_text(encoding="utf-8")

    def _scenarios(self, plan: RoadmapPlan) -> Dict[str, JsonValue]:
        """Return the figures of each scenario, in the graph's order.

        Args:
            plan (RoadmapPlan): The plan drawn.

        Returns:
            Dict[str, JsonValue]: The figures by scenario name.
        """
        found: Dict[str, JsonValue] = {}
        for schedule in plan.schedules:
            end_h = self.end_h(schedule)
            found[schedule.name] = {
                "name": schedule.name,
                "K": schedule.lanes,
                "hf": schedule.review_factor,
                "end": round(end_h, 2),
                "date": self.days.day(plan, end_h),
                "busy": round(self.busy(plan, schedule), 2),
            }
        self.logger.debug("Figured %d scenarios.", len(found))
        return found

    def _row(
        self,
        plan: RoadmapPlan,
        row: RoadmapTicketRow,
        phase: int,
        node: GraphTicket,
        areas: Dict[str, List[str]],
        waves: Dict[str, int],
        starts_h: Dict[str, Dict[str, float]],
        ends_h: Dict[str, Dict[str, float]],
    ) -> Dict[str, JsonValue]:
        """Return what the chart draws of one ticket.

        Args:
            plan (RoadmapPlan): The plan drawn.
            row (RoadmapTicketRow): The roadmap row of the ticket.
            phase (int): The index of its phase in the plan's phases.
            node (GraphTicket): The ticket in the graph.
            areas (Dict[str, List[str]]): The areas of each ticket.
            waves (Dict[str, int]): The wave of each ticket.
            starts_h (Dict[str, Dict[str, float]]): The start hour of each ticket, by scenario name.
            ends_h (Dict[str, Dict[str, float]]): The merge hour of each ticket, by scenario name.

        Returns:
            Dict[str, JsonValue]: The ticket, with ``done``, its field wait or its hours.
        """
        found: Dict[str, JsonValue] = {
            "id": row.id,
            "p": phase,
            "ti": row.title,
            "sz": node.size,
            "sp": row.sprint,
            "x": [*node.external],
            "d": [dep for dep in node.deps if dep not in plan.merged],
            "a": [*sorted(areas[row.id])],
        }
        if row.id in plan.merged:
            found["done"] = True
        elif row.id in plan.field and node.field is not None:
            found["fd"] = [node.field.after, node.field.start, node.field.end]
        else:
            found["c"] = int(row.id in plan.critical)
            found["l"] = waves[row.id]
            found["s"] = {name: round(hours[row.id], 2) for name, hours in starts_h.items()}
            found["f"] = {name: round(hours[row.id], 2) for name, hours in ends_h.items()}
        self.logger.debug("Drew the row of %s.", row.id)
        return found

    def _data(self, plan: RoadmapPlan) -> Dict[str, JsonValue]:
        """Return what the page's script draws.

        Args:
            plan (RoadmapPlan): The plan drawn.

        Returns:
            Dict[str, JsonValue]: The calendar, the critical path, the scenarios, the tickets and the phases.
        """
        rows = {row.id: row for row in plan.rows}
        numbers = sorted({self._id_key(ident)[0] for ident in rows})
        nodes = {node.id: node for node in plan.graph.tickets}
        areas = {entry.key: entry.values for entry in plan.areas}
        waves = {entry.key: entry.count for entry in plan.waves}
        starts_h = {item.name: {entry.key: entry.hours_h for entry in item.starts_h} for item in plan.schedules}
        ends_h = {item.name: {entry.key: entry.hours_h for entry in item.ends_h} for item in plan.schedules}
        tickets: List[JsonValue] = [
            self._row(
                plan,
                rows[ident],
                numbers.index(self._id_key(ident)[0]),
                nodes[ident],
                areas,
                waves,
                starts_h,
                ends_h,
            )
            for ident in self.ordered(nodes)
        ]
        self.logger.debug("Gathered the data of %d tickets.", len(tickets))
        return {
            "asOf": plan.as_of.isoformat(),
            "cal": [*plan.calendar],
            "hday": plan.graph.hours.per_day_h,
            "crit": [*plan.critical],
            "sc": self._scenarios(plan),
            "t": tickets,
            "agent": {entry.key: entry.hours_h for entry in plan.graph.hours.agent},
            "ext": {group.key: [list(item) for item in group.items] for group in plan.graph.external_items},
            "phases": [*plan.phases],
        }

    ############################
    # Publicly Exposed Methods #
    ############################

    def ordered(self, idents: Iterable[str]) -> List[str]:
        """Return ticket IDs in ID order.

        Args:
            idents (Iterable[str]): The IDs.

        Returns:
            List[str]: The IDs, by phase number then ticket number.
        """
        found = sorted(idents, key=self._id_key)
        self.logger.debug("Ordered %d tickets by ID.", len(found))
        return found

    def end_h(self, schedule: ScenarioSchedule) -> float:
        """Return the hour the last ticket of a scenario is merged.

        Args:
            schedule (ScenarioSchedule): The scenario.

        Returns:
            float: The hour, 0 when the scenario holds no ticket.
        """
        return max((entry.hours_h for entry in schedule.ends_h), default=0.0)

    def busy(self, plan: RoadmapPlan, schedule: ScenarioSchedule) -> float:
        """Return the share of a scenario the reviewer spends reviewing.

        Args:
            plan (RoadmapPlan): The plan.
            schedule (ScenarioSchedule): One of its scenarios.

        Returns:
            float: The review hours of the software tickets over the scenario's end, 0 when it ends at hour 0.
        """
        end_h = self.end_h(schedule)
        sizes = {node.id: node.size for node in plan.graph.tickets}
        human_h = {entry.key: entry.hours_h for entry in plan.graph.hours.human}
        review_h = sum(human_h[sizes[ident]] * schedule.review_factor for ident in plan.software)
        self.logger.debug("Scenario %s ends at hour %s.", schedule.name, end_h)
        return review_h / end_h if end_h else 0.0

    def html(self, plan: RoadmapPlan) -> str:
        """Return the interactive page of a plan: the template with its figures and data.

        Args:
            plan (RoadmapPlan): The plan drawn.

        Returns:
            str: The page.
        """
        ranks_h = {entry.key: entry.hours_h for entry in plan.ranks_h}
        critical_h = ranks_h[plan.critical[0]] if plan.critical else 0.0
        figures = {
            "__TOTAL__": str(len(plan.graph.tickets)),
            "__MERGED__": str(len(plan.merged)),
            "__AS_OF__": plan.as_of.isoformat(),
            "__SOFT__": str(len(plan.software)),
            "__FIELD_N__": str(len(plan.field)),
            "__PHASE_N__": str(len(plan.phases)),
            "__CRIT_N__": str(len(plan.critical)),
            "__CRIT_H__": f"{critical_h:.0f}",
        }
        text = self._text()
        for token, value in figures.items():
            text = text.replace(token, value)
        data = json.dumps(self._data(plan), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        self.logger.info("Drew the interactive page of %d tickets.", len(plan.graph.tickets))
        return text.replace(self.DATA_TOKEN, data)
