from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.ticket.schedule.plan.plan import RoadmapPlan
from hscaffold.module.ticket.schedule.chart.chart import GanttChart
from hscaffold.module.ticket.schedule.day.day import WorkingDays


class PlanPage:
    """The page of the parallel plan: its head, and the generated text between its markers (REQ-T04-12).

    Attributes:
        START (ClassVar[str]): The marker that opens the generated text.
        END (ClassVar[str]): The marker that closes it.
        TEMPLATE (ClassVar[str]): The head of a new page, relative to ``conf/templates/``.
        days (WorkingDays): The calendar of working days.
        chart (GanttChart): The figures of the scenarios, the same as the chart's.
        given_head (Optional[str]): The head of a new page, the shipped one when ``None``.
        logger (Logger): Logger instance.

    Notes:
        - **The same plan gives the same text**, nothing depends on the clock.
    """

    START: ClassVar[str] = "<!-- gantt:plan -->"
    END: ClassVar[str] = "<!-- /gantt:plan -->"
    TEMPLATE: ClassVar[str] = "ticket/schedule/page.md"

    def __init__(
        self, days: Optional[WorkingDays] = None, head: Optional[str] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the writer of the page.

        Args:
            days (Optional[WorkingDays]): The calendar of working days.
            head (Optional[str]): The head of a new page, the shipped one when ``None``.
            logger (Optional[Logger]): Logger instance.
        """
        self.days = days if days else WorkingDays()
        self.chart = GanttChart(self.days)
        self.given_head = head
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _listed(self, idents: List[str], titles: Dict[str, str]) -> List[str]:
        """Return one bullet per ticket, in ID order.

        Args:
            idents (List[str]): The tickets.
            titles (Dict[str, str]): The title of each ticket.

        Returns:
            List[str]: The bullets, ``- None.`` alone when there is no ticket.
        """
        found = [f"- {ident}: {titles[ident]}" for ident in self.chart.ordered(idents)]
        self.logger.debug("Listed %d tickets.", len(found))
        return found if found else ["- None."]

    def _mermaid(self, title: str, bars: List[str]) -> List[str]:
        """Return a mermaid Gantt block.

        Args:
            title (str): The chart's title.
            bars (List[str]): Its bars.

        Returns:
            List[str]: The lines of the block.
        """
        self.logger.debug("Charting %d bars.", len(bars))
        head = ["```mermaid", "gantt", f"    title {title}", "    dateFormat YYYY-MM-DD", "    axisFormat %d %b"]
        return [*head, *bars, "```"]

    def _timeline(self, plan: RoadmapPlan) -> List[str]:
        """Return the timeline: the merged count, the table of the scenarios and its chart.

        Args:
            plan (RoadmapPlan): The plan written.

        Returns:
            List[str]: The lines of the section.
        """
        table = [
            "| Scenario | Lanes | Review factor | Working days | Built by | Review load |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        bars: List[str] = []
        for index, schedule in enumerate(plan.schedules):
            end_h = self.chart.end_h(schedule)
            end = self.days.day(plan, end_h)
            table.append(
                f"| {schedule.name} | {schedule.lanes} | {schedule.review_factor} | "
                f"{end_h / plan.graph.hours.per_day_h:.0f} | {end} | {self.chart.busy(plan, schedule) * 100:.0f} % |"
            )
            label = schedule.name.replace(":", "").replace(",", "")
            bars.append(f"    {label} :s{index}, {plan.as_of.isoformat()}, {end}")
        self.logger.debug("Wrote the timeline of %d scenarios.", len(bars))
        merged = f"{len(plan.merged)} of the {len(plan.graph.tickets)} tickets are merged."
        return [
            "## Timeline",
            "",
            f"As of {plan.as_of.isoformat()}: {merged}",
            "",
            *table,
            "",
            *self._mermaid("Building the software tickets, by scenario", bars),
        ]

    def _phases(self, plan: RoadmapPlan) -> List[str]:
        """Return the chart of the phases, on the first scenario with the most lanes.

        Args:
            plan (RoadmapPlan): The plan written.

        Returns:
            List[str]: The lines of the chart, one bar per phase that has software tickets.
        """
        titles = {row.id: row.phase_title.replace(":", "", 1) for row in plan.rows}
        bars: List[str] = []
        for schedule in sorted(plan.schedules, key=lambda item: -item.lanes)[:1]:
            starts_h = {entry.key: entry.hours_h for entry in schedule.starts_h}
            ends_h = {entry.key: entry.hours_h for entry in schedule.ends_h}
            for index, phase in enumerate(plan.phases):
                mine = [ident for ident in plan.software if titles[ident] == phase]
                if not mine:
                    self.logger.debug("Phase %d has no software ticket.", index)
                    continue
                first = self.days.day(plan, min(starts_h[ident] for ident in mine))
                last = self.days.day(plan, max(ends_h[ident] for ident in mine))
                bars.append(f"    {phase.replace(',', '')} ({len(mine)}) :p{index}, {first}, {last}")
        self.logger.debug("Charted %d phases.", len(bars))
        return self._mermaid("Phases, with the most lanes", bars)

    def _dependencies(self, plan: RoadmapPlan) -> List[str]:
        """Return the dependencies: the merged and ready tickets, the critical path and the waves.

        Args:
            plan (RoadmapPlan): The plan written.

        Returns:
            List[str]: The lines of the section.
        """
        titles = {row.id: row.title for row in plan.rows}
        waves_of = {entry.key: entry.count for entry in plan.waves}
        ranks_h = {entry.key: entry.hours_h for entry in plan.ranks_h}
        ready = [ident for ident in plan.software if waves_of[ident] == 1]
        critical_h = ranks_h[plan.critical[0]] if plan.critical else 0.0
        found = [
            "## Dependencies",
            "",
            "**Done**, merged on the development branch:",
            "",
            *self._listed(plan.merged, titles),
            "",
            "**Ready now**, every ticket they need merged:",
            "",
            *self._listed(ready, titles),
            "",
            f"**Critical path**, {len(plan.critical)} tickets and {critical_h:.0f} hours of work:",
            "",
            " → ".join(plan.critical),
        ]
        waves = sorted({waves_of[ident] for ident in plan.software})
        for wave in waves:
            mine = [ident for ident in plan.software if waves_of[ident] == wave]
            found += ["", f"### Wave {wave}", "", *self._listed(mine, titles)]
        self.logger.debug("Wrote the dependencies of %d waves.", len(waves))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def head(self) -> str:
        """Return the head of a new plan page.

        Returns:
            str: The head given, else the shipped one.
        """
        if self.given_head is not None:
            return self.given_head
        path = AppConfigFile().templates().joinpath(*self.TEMPLATE.split("/"))
        self.logger.debug("Reading the template %s.", path)
        return path.read_text(encoding="utf-8")

    def block(self, plan: RoadmapPlan) -> str:
        """Return the generated text of the plan page.

        Args:
            plan (RoadmapPlan): The plan written.

        Returns:
            str: The text between the markers, the markers included.
        """
        lines = [
            self.START,
            "",
            *self._timeline(plan),
            "",
            *self._phases(plan),
            "",
            *self._dependencies(plan),
            "",
            self.END,
        ]
        self.logger.info("Wrote %d lines of the plan page.", len(lines))
        return "\n".join(lines)

    def with_block(self, page: str, block: str) -> str:
        """Put the generated text between the markers of a page, or at its end when it has not both.

        Args:
            page (str): The page.
            block (str): The generated text, markers included.

        Returns:
            str: The page with the text.
        """
        start = page.find(self.START)
        end = page.find(self.END, start)
        if start < 0 or end < 0:
            self.logger.debug("The page has no marked part, adding the text at its end.")
            return page.rstrip() + "\n\n" + block + "\n"
        self.logger.debug("Replacing the marked part of the page.")
        return page[:start] + block + page[end + len(self.END) :]
