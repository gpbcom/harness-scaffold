from __future__ import annotations

import re
from datetime import date
from typing import ClassVar, Dict, List, Optional

import pytest

from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.schedule.entry.hour.hour import HourEntry
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.plan.plan import RoadmapPlan
from hscaffold.model.module.ticket.schedule.timeline.timeline import ScenarioSchedule
from hscaffold.module.ticket.schedule.page.page import PlanPage


class TestPlanPage:
    PHASES: ClassVar[List[str]] = ["P0 Foundations", "P1 Engine"]
    MERMAID: ClassVar[str] = r"```mermaid\n(.*?)\n```"

    def _ticket(self, ident: str, title: str, sprint: str) -> RoadmapTicketRow:
        number = ident[1 : ident.index(".")]
        return RoadmapTicketRow(
            id=ident,
            title=title,
            phase_title=self.PHASES[int(number)],
            phase_page=f"phases/p{number}.md",
            sprint=sprint,
            delivers="Something.",
            where="src",
            done_when="It works.",
        )

    def _schedule(self, name: str, lanes: int, factor: float, hours: Dict[str, List[float]]) -> ScenarioSchedule:
        return ScenarioSchedule(
            name=name,
            lanes=lanes,
            review_factor=factor,
            starts_h=[HourEntry(key=ident, hours_h=pair[0]) for ident, pair in hours.items()],
            ends_h=[HourEntry(key=ident, hours_h=pair[1]) for ident, pair in hours.items()],
        )

    def _plan(
        self,
        merged: Optional[List[str]] = None,
        critical: Optional[List[str]] = None,
        first_title: str = "Start the engine",
    ) -> RoadmapPlan:
        done = ["T0.01"] if merged is None else merged
        path = ["T1.01", "T1.02"] if critical is None else critical
        graph = TicketGraph.model_validate(
            {
                "hours": {"agent": {"S": 1.0, "M": 2.0}, "human": {"S": 2.0, "M": 4.0}, "per_day": 8.0},
                "lanes": [["one-lane", 1, 1.0], ["two-lanes", 2, 0.5]],
                "external_items": {"partner": [["X1", "2026-03-02", "A partner"]]},
                "tickets": {
                    "T1.04": {"size": "S"},
                    "T1.02": {"size": "S", "deps": ["T1.01"]},
                    "T0.01": {"size": "S"},
                    "T1.03": {
                        "size": "S",
                        "deps": ["T1.02"],
                        "field": {"after": "X1", "start": "2026-03-02", "end": "2026-03-06"},
                    },
                    "T1.01": {"size": "M", "deps": ["T0.01"], "external": ["X1"]},
                },
            }
        )
        return RoadmapPlan(
            as_of=date(2026, 1, 5),
            graph=graph,
            rows=[
                self._ticket("T0.01", "Lay the ground", "S1"),
                self._ticket("T1.01", first_title, "S2"),
                self._ticket("T1.02", "Run the plan", "S3"),
                self._ticket("T1.03", "Accept it in the field", "S4"),
                self._ticket("T1.04", "Write the guide", "S2"),
            ],
            phases=self.PHASES,
            merged=done,
            software=["T1.04", "T1.01", "T1.02"],
            field=["T1.03"],
            critical=path,
            areas=[
                ListEntry(key="T0.01", values=["core"]),
                ListEntry(key="T1.01", values=["core", "engine"]),
                ListEntry(key="T1.02", values=["engine"]),
                ListEntry(key="T1.03", values=[]),
                ListEntry(key="T1.04", values=["docs"]),
            ],
            ranks_h=[HourEntry(key=ident, hours_h=8.6) for ident in path[:1]],
            waves=[
                CountEntry(key="T1.04", count=1),
                CountEntry(key="T1.01", count=1),
                CountEntry(key="T1.02", count=2),
            ],
            schedules=[
                self._schedule(
                    "one-lane",
                    1,
                    1.0,
                    {"T1.01": [0.0, 6.333333], "T1.04": [6.333333, 9.0], "T1.02": [9.0, 17.666667]},
                ),
                self._schedule(
                    "two-lanes",
                    2,
                    0.5,
                    {"T1.01": [0.0, 4.0], "T1.04": [0.0, 3.0], "T1.02": [4.0, 11.0]},
                ),
            ],
            unlocked=self._schedule("unlocked", 6, 1.0, {}),
            calendar=["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08"],
        )

    def _block(self, plan: RoadmapPlan) -> str:
        return PlanPage().block(plan)

    def _section(self, block: str, heading: str, following: str) -> List[str]:
        lines = block.split("\n")
        first = next(index for index, line in enumerate(lines) if line.startswith(heading))
        last = next(index for index, line in enumerate(lines[first + 1 :], first + 1) if line.startswith(following))
        return [line for line in lines[first + 1 : last] if line]

    def test_the_block_opens_and_closes_with_the_marker_lines(self) -> None:
        lines = self._block(self._plan()).split("\n")

        assert lines[0] == "<!-- gantt:plan -->"
        assert lines[-1] == "<!-- /gantt:plan -->"

    def test_the_timeline_says_how_many_tickets_are_merged(self) -> None:
        lines = self._block(self._plan()).split("\n")

        assert "## Timeline" in lines
        assert "As of 2026-01-05: 1 of the 5 tickets are merged." in lines

    def test_the_table_has_one_row_per_scenario_in_graph_order(self) -> None:
        lines = self._block(self._plan()).split("\n")

        header = lines.index("| Scenario | Lanes | Review factor | Working days | Built by | Review load |")
        assert lines[header + 1 : header + 4] == [
            "| --- | --- | --- | --- | --- | --- |",
            "| one-lane | 1 | 1.0 | 2 | 2026-01-07 | 45 % |",
            "| two-lanes | 2 | 0.5 | 1 | 2026-01-06 | 36 % |",
        ]

    def test_the_first_chart_has_one_bar_per_scenario_from_the_day_of_the_plan(self) -> None:
        charts = re.findall(self.MERMAID, self._block(self._plan()), re.DOTALL)

        assert len(charts) == 2
        assert charts[0].startswith("gantt")
        for name, end in (("one-lane", "2026-01-07"), ("two-lanes", "2026-01-06")):
            bars = [line for line in charts[0].split("\n") if name in line]
            assert len(bars) == 1
            assert "2026-01-05" in bars[0]
            assert end in bars[0]

    def test_the_second_chart_has_one_bar_per_phase_with_software_on_the_most_lanes(self) -> None:
        charts = re.findall(self.MERMAID, self._block(self._plan()), re.DOTALL)

        assert charts[1].startswith("gantt")
        assert "P0 Foundations" not in charts[1]
        bars = [line for line in charts[1].split("\n") if "P1 Engine" in line]
        assert len(bars) == 1
        assert "2026-01-05" in bars[0]
        assert "2026-01-06" in bars[0]
        assert "2026-01-07" not in charts[1]

    def test_the_dependencies_list_the_merged_tickets_then_those_ready_now(self) -> None:
        block = self._block(self._plan())

        assert "## Dependencies" in block.split("\n")
        assert self._section(block, "**Done**", "**Ready now**") == ["- T0.01: Lay the ground"]
        assert self._section(block, "**Ready now**", "**Critical path**") == [
            "- T1.01: Start the engine",
            "- T1.04: Write the guide",
        ]
        assert "**Done**, merged on the development branch:" in block.split("\n")
        assert "**Ready now**, every ticket they need merged:" in block.split("\n")

    def test_the_critical_path_gives_its_tickets_and_its_hours(self) -> None:
        block = self._block(self._plan())

        assert "**Critical path**, 2 tickets and 9 hours of work:" in block.split("\n")
        assert self._section(block, "**Critical path**", "### Wave") == ["T1.01 → T1.02"]

    def test_each_wave_lists_its_tickets_in_id_order(self) -> None:
        lines = [line for line in self._block(self._plan()).split("\n") if line]

        assert lines[lines.index("### Wave 1") :] == [
            "### Wave 1",
            "- T1.01: Start the engine",
            "- T1.04: Write the guide",
            "### Wave 2",
            "- T1.02: Run the plan",
            "<!-- /gantt:plan -->",
        ]

    def test_nothing_merged_and_no_critical_path_are_said_so(self) -> None:
        block = self._block(self._plan(merged=[], critical=[]))

        assert self._section(block, "**Done**", "**Ready now**") == ["- None."]
        assert "**Critical path**, 0 tickets and 0 hours of work:" in block.split("\n")

    def test_the_same_plan_gives_the_same_text(self) -> None:
        assert self._block(self._plan()) == self._block(self._plan())

    def test_the_shipped_head_is_titled_and_names_the_command_that_writes_the_block(self) -> None:
        head = PlanPage().head()

        assert head.startswith("# Parallel plan")
        assert "hscaffold board gantt" in head

    def test_a_given_head_is_returned_as_it_is(self) -> None:
        assert PlanPage(head="# Parallel plan\n\nMine.").head() == "# Parallel plan\n\nMine."

    def test_only_the_text_between_the_markers_is_replaced(self) -> None:
        before = "# Mine  \n\n\tIntro.\n\n"
        after = "\n\n## Notes\n\n\n"
        page = f"{before}{PlanPage.START}\nold\n{PlanPage.END}{after}"
        block = f"{PlanPage.START}\nnew\n{PlanPage.END}"

        assert PlanPage().with_block(page, block) == f"{before}{block}{after}"

    @pytest.mark.parametrize(
        "page",
        [
            "# Mine\n\nIntro.\n\n\n",
            "# Mine\n\nIntro.",
            "# Mine\n\nIntro.\n<!-- gantt:plan -->\nhalf\n",
            "# Mine\n\nIntro.\nhalf\n<!-- /gantt:plan -->\n",
        ],
    )
    def test_a_page_without_both_markers_gets_the_block_at_its_end(self, page: str) -> None:
        block = f"{PlanPage.START}\nnew\n{PlanPage.END}"

        assert PlanPage().with_block(page, block) == f"{page.rstrip()}\n\n{block}\n"
