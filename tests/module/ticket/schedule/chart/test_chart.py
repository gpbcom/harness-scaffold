from __future__ import annotations

import json
import re
from datetime import date
from typing import ClassVar, Dict, List, Optional

import pytest
from pydantic import JsonValue, TypeAdapter

from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.schedule.entry.hour.hour import HourEntry
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.plan.plan import RoadmapPlan
from hscaffold.model.module.ticket.schedule.timeline.timeline import ScenarioSchedule
from hscaffold.module.ticket.schedule.chart.chart import GanttChart


class TestGanttChart:
    PHASES: ClassVar[List[str]] = ["P0 Foundations", "P1 Engine"]
    ELEMENT: ClassVar[str] = r'<script id="plan-data" type="application/json">(.*?)</script>'
    TOKEN: ClassVar[str] = r"__[A-Z_]+__"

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

    def _embedded(self, html: str) -> str:
        found = re.findall(self.ELEMENT, html, re.DOTALL)
        assert len(found) == 1
        return found[0]

    def _object(self, value: JsonValue) -> Dict[str, JsonValue]:
        return TypeAdapter(Dict[str, JsonValue]).validate_python(value)

    def _data(self, plan: RoadmapPlan) -> Dict[str, JsonValue]:
        return self._object(json.loads(self._embedded(GanttChart().html(plan))))

    def _scenarios(self, plan: RoadmapPlan) -> Dict[str, Dict[str, JsonValue]]:
        return TypeAdapter(Dict[str, Dict[str, JsonValue]]).validate_python(self._data(plan)["sc"])

    def _rows(self, plan: RoadmapPlan) -> List[Dict[str, JsonValue]]:
        return TypeAdapter(List[Dict[str, JsonValue]]).validate_python(self._data(plan)["t"])

    def test_the_shipped_template_is_filled_with_no_token_left(self) -> None:
        html = GanttChart().html(self._plan())

        assert re.findall(self.TOKEN, html) == []

    def test_the_data_holds_the_day_the_calendar_and_the_critical_path(self) -> None:
        data = self._data(self._plan())

        assert data["asOf"] == "2026-01-05"
        assert data["cal"] == ["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08"]
        assert data["hday"] == 8.0
        assert data["crit"] == ["T1.01", "T1.02"]
        assert data["agent"] == {"S": 1.0, "M": 2.0}
        assert data["ext"] == {"partner": [["X1", "2026-03-02", "A partner"]]}
        assert data["phases"] == self.PHASES

    def test_the_scenarios_are_those_of_the_graph_in_its_order(self) -> None:
        scenarios = self._scenarios(self._plan())

        assert list(scenarios) == ["one-lane", "two-lanes"]
        assert scenarios["one-lane"] == {
            "name": "one-lane",
            "K": 1,
            "hf": 1.0,
            "end": 17.67,
            "date": "2026-01-07",
            "busy": 0.45,
        }
        assert scenarios["two-lanes"] == {
            "name": "two-lanes",
            "K": 2,
            "hf": 0.5,
            "end": 11.0,
            "date": "2026-01-06",
            "busy": 0.36,
        }

    def test_a_scenario_that_ends_at_hour_zero_loads_nobody(self) -> None:
        nothing = {ident: [0.0, 0.0] for ident in ("T1.01", "T1.02", "T1.04")}
        schedules = [self._schedule("one-lane", 1, 1.0, nothing), self._schedule("two-lanes", 2, 0.5, nothing)]

        scenario = self._scenarios(self._plan().model_copy(update={"schedules": schedules}))["one-lane"]

        assert scenario["end"] == 0.0
        assert scenario["busy"] == 0.0
        assert scenario["date"] == "2026-01-05"

    def test_there_is_one_row_per_ticket_of_the_graph_in_id_order(self) -> None:
        rows = self._rows(self._plan())

        assert [row["id"] for row in rows] == ["T0.01", "T1.01", "T1.02", "T1.03", "T1.04"]

    def test_a_merged_ticket_is_marked_done_and_has_no_hours(self) -> None:
        row = self._rows(self._plan())[0]

        assert row == {
            "id": "T0.01",
            "p": 0,
            "ti": "Lay the ground",
            "sz": "S",
            "sp": "S1",
            "x": [],
            "d": [],
            "a": ["core"],
            "done": True,
        }

    def test_a_software_ticket_holds_its_wave_and_its_hours_in_each_scenario(self) -> None:
        rows = self._rows(self._plan())

        assert rows[1] == {
            "id": "T1.01",
            "p": 1,
            "ti": "Start the engine",
            "sz": "M",
            "sp": "S2",
            "x": ["X1"],
            "d": [],
            "a": ["core", "engine"],
            "c": 1,
            "l": 1,
            "s": {"one-lane": 0.0, "two-lanes": 0.0},
            "f": {"one-lane": 6.33, "two-lanes": 4.0},
        }
        assert rows[2]["d"] == ["T1.01"]
        assert rows[2]["c"] == 1
        assert rows[2]["l"] == 2
        assert rows[2]["s"] == {"one-lane": 9.0, "two-lanes": 4.0}
        assert rows[2]["f"] == {"one-lane": 17.67, "two-lanes": 11.0}
        assert rows[4]["c"] == 0

    def test_a_field_ticket_holds_its_wait_and_no_hours(self) -> None:
        row = self._rows(self._plan())[3]

        assert row == {
            "id": "T1.03",
            "p": 1,
            "ti": "Accept it in the field",
            "sz": "S",
            "sp": "S4",
            "x": [],
            "d": ["T1.02"],
            "a": [],
            "fd": ["X1", "2026-03-02", "2026-03-06"],
        }

    def test_a_closing_tag_in_a_title_cannot_end_the_data_element(self) -> None:
        title = "Close </script> the café"

        embedded = self._embedded(GanttChart().html(self._plan(first_title=title)))

        assert "</" not in embedded
        assert "<\\/script> the café" in embedded
        assert self._rows(self._plan(first_title=title))[1]["ti"] == title

    def test_the_same_plan_gives_the_same_text(self) -> None:
        assert GanttChart().html(self._plan()) == GanttChart().html(self._plan())

    def test_a_given_template_is_used_with_its_tokens_replaced(self) -> None:
        template = "<p>__TOTAL__ __MERGED__ __AS_OF__ __SOFT__ __FIELD_N__ __PHASE_N__ __CRIT_N__ __CRIT_H__</p>"

        html = GanttChart(template=template).html(self._plan())

        assert html == "<p>5 1 2026-01-05 3 1 2 2 9</p>"

    def test_the_data_token_of_a_given_template_takes_the_compact_data(self) -> None:
        html = GanttChart(template=GanttChart.DATA_TOKEN).html(self._plan())

        assert html.startswith('{"asOf":"2026-01-05",')
        assert self._object(json.loads(html))["hday"] == 8.0

    @pytest.mark.parametrize(("critical", "expected"), [([], "0 0"), (["T1.01"], "1 9")])
    def test_the_critical_hours_are_those_of_the_first_critical_ticket(
        self, critical: List[str], expected: str
    ) -> None:
        html = GanttChart(template="__CRIT_N__ __CRIT_H__").html(self._plan(critical=critical))

        assert html == expected
