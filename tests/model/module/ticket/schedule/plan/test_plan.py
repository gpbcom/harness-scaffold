from __future__ import annotations

# Standard library imports
from datetime import date
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.schedule.entry.hour.hour import HourEntry
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.hour.hour import GraphHours
from hscaffold.model.module.ticket.schedule.node.node import GraphTicket
from hscaffold.model.module.ticket.schedule.plan.exception import (
    SEInvalidRoadmapPlanException,
    SERoadmapPlanInvalidAreas,
    SERoadmapPlanInvalidAsOf,
    SERoadmapPlanInvalidCalendar,
    SERoadmapPlanInvalidGraph,
    SERoadmapPlanInvalidPhases,
    SERoadmapPlanInvalidRanksH,
    SERoadmapPlanInvalidRows,
    SERoadmapPlanInvalidSchedules,
    SERoadmapPlanInvalidTickets,
    SERoadmapPlanInvalidUnlocked,
    SERoadmapPlanInvalidWaves,
    SERoadmapPlanUnknownTicket,
)
from hscaffold.model.module.ticket.schedule.plan.plan import RoadmapPlan
from hscaffold.model.module.ticket.schedule.scenario.scenario import GraphScenario
from hscaffold.model.module.ticket.schedule.timeline.timeline import ScenarioSchedule


def a_graph() -> TicketGraph:
    return TicketGraph(
        about="A sample graph.",
        hours=GraphHours(
            agent=[HourEntry(key="S", hours_h=0.5), HourEntry(key="M", hours_h=1.0)],
            human=[HourEntry(key="S", hours_h=0.25), HourEntry(key="M", hours_h=0.5)],
            per_day=8.0,
        ),
        lanes=[GraphScenario(name="k2", lanes=2, review_factor=1.0)],
        tickets=[
            GraphTicket(id="T1.01", size="S", area="src/a/"),
            GraphTicket(id="T1.02", deps=["T1.01"], size="M", area="src/b/"),
        ],
    )


def a_row(ticket_id: str) -> RoadmapTicketRow:
    return RoadmapTicketRow(
        id=ticket_id,
        title="A ticket",
        phase_title="P1 Core",
        phase_page="docs/specs/00-vision/roadmap/phases/p1.md",
        sprint="S1",
        delivers="The work.",
        where="src/",
        done_when="The tests pass.",
    )


def a_schedule(name: str) -> ScenarioSchedule:
    return ScenarioSchedule(
        name=name,
        lanes=2,
        review_factor=1.0,
        starts_h=[HourEntry(key="T1.01", hours_h=0.0), HourEntry(key="T1.02", hours_h=0.75)],
        ends_h=[HourEntry(key="T1.01", hours_h=0.75), HourEntry(key="T1.02", hours_h=2.25)],
    )


def valid_data() -> Dict[
    str, Union[JsonValue, TicketGraph, ScenarioSchedule, List[str], List[RoadmapTicketRow], List[ScenarioSchedule]]
]:
    return {
        "as_of": "2026-12-29",
        "graph": a_graph(),
        "rows": [a_row("T1.01"), a_row("T1.02")],
        "phases": ["P0 Foundations", "P1 Core"],
        "schedules": [a_schedule("k2")],
        "unlocked": a_schedule("unlocked"),
        "calendar": ["2026-12-29", "2026-12-30"],
    }


class TestRoadmapPlan:
    def test_defaults(self) -> None:
        plan = RoadmapPlan.model_validate(valid_data())

        assert plan.merged == []
        assert plan.software == []
        assert plan.field == []
        assert plan.critical == []
        assert plan.areas == []
        assert plan.ranks_h == []
        assert plan.waves == []
        for name in ("as_of", "graph", "rows", "phases", "schedules", "unlocked", "calendar"):
            assert RoadmapPlan.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        data = valid_data()
        data.update(
            phases=[" P0 Foundations ", "P1 Core"],
            merged=["T1.01"],
            software=["T1.01", "T1.02"],
            field=["T1.02"],
            critical=["T1.01", "T1.02"],
            areas={"T1.01": ["src/a/"], "T1.02": ["src/b/"]},
            ranks_h={"T1.01": 2.25, "T1.02": 1.5},
            waves={"T1.01": 1, "T1.02": 2},
        )

        plan = RoadmapPlan.model_validate(data)

        assert plan.as_of == date(2026, 12, 29)
        assert plan.graph == a_graph()
        assert plan.rows == [a_row("T1.01"), a_row("T1.02")]
        assert plan.phases == ["P0 Foundations", "P1 Core"]
        assert plan.merged == ["T1.01"]
        assert plan.software == ["T1.01", "T1.02"]
        assert plan.field == ["T1.02"]
        assert plan.critical == ["T1.01", "T1.02"]
        assert plan.areas == [ListEntry(key="T1.01", values=["src/a/"]), ListEntry(key="T1.02", values=["src/b/"])]
        assert plan.ranks_h == [HourEntry(key="T1.01", hours_h=2.25), HourEntry(key="T1.02", hours_h=1.5)]
        assert plan.waves == [CountEntry(key="T1.01", count=1), CountEntry(key="T1.02", count=2)]
        assert plan.schedules == [a_schedule("k2")]
        assert plan.unlocked == a_schedule("unlocked")
        assert plan.calendar == ["2026-12-29", "2026-12-30"]

    @pytest.mark.parametrize(
        ("field", "default"),
        [
            ("merged", []),
            ("software", []),
            ("field", []),
            ("critical", []),
            ("areas", []),
            ("ranks_h", []),
            ("waves", []),
        ],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        plan = RoadmapPlan.model_validate({**valid_data(), field: None})

        assert getattr(plan, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("as_of", None, SERoadmapPlanInvalidAsOf),
            ("as_of", "tomorrow", SERoadmapPlanInvalidAsOf),
            ("as_of", "2026-02-30", SERoadmapPlanInvalidAsOf),
            ("as_of", 20261229, SERoadmapPlanInvalidAsOf),
            ("graph", None, SERoadmapPlanInvalidGraph),
            ("graph", "graph", SERoadmapPlanInvalidGraph),
            ("graph", 5, SERoadmapPlanInvalidGraph),
            ("rows", None, SERoadmapPlanInvalidRows),
            ("rows", "T1.01", SERoadmapPlanInvalidRows),
            ("rows", [5], SERoadmapPlanInvalidRows),
            ("phases", None, SERoadmapPlanInvalidPhases),
            ("phases", [], SERoadmapPlanInvalidPhases),
            ("phases", "P1 Core", SERoadmapPlanInvalidPhases),
            ("phases", ["  "], SERoadmapPlanInvalidPhases),
            ("phases", [5], SERoadmapPlanInvalidPhases),
            ("merged", "T1.01", SERoadmapPlanInvalidTickets),
            ("merged", ["T1.1"], SERoadmapPlanInvalidTickets),
            ("software", [5], SERoadmapPlanInvalidTickets),
            ("field", ["K01"], SERoadmapPlanInvalidTickets),
            ("critical", [""], SERoadmapPlanInvalidTickets),
            ("areas", ["src/a/"], SERoadmapPlanInvalidAreas),
            ("areas", {"T1.01": "src/a/"}, SERoadmapPlanInvalidAreas),
            ("areas", {"T1.01": [5]}, SERoadmapPlanInvalidAreas),
            ("areas", {"K01": ["src/a/"]}, SERoadmapPlanInvalidAreas),
            ("areas", [ListEntry(key="K01", values=[])], SERoadmapPlanInvalidAreas),
            (
                "areas",
                [ListEntry(key="T1.01", values=[]), ListEntry(key="T1.01", values=[])],
                SERoadmapPlanInvalidAreas,
            ),
            ("ranks_h", [1.0], SERoadmapPlanInvalidRanksH),
            ("ranks_h", {"T1.01": -1.0}, SERoadmapPlanInvalidRanksH),
            ("ranks_h", {"T1.01": "1"}, SERoadmapPlanInvalidRanksH),
            ("ranks_h", {"T1.01": True}, SERoadmapPlanInvalidRanksH),
            ("ranks_h", [HourEntry(key="K01", hours_h=1)], SERoadmapPlanInvalidRanksH),
            (
                "ranks_h",
                [HourEntry(key="T1.01", hours_h=1), HourEntry(key="T1.01", hours_h=2)],
                SERoadmapPlanInvalidRanksH,
            ),
            ("waves", [1], SERoadmapPlanInvalidWaves),
            ("waves", {"T1.01": 0}, SERoadmapPlanInvalidWaves),
            ("waves", {"T1.01": 1.5}, SERoadmapPlanInvalidWaves),
            ("waves", {"T1.01": True}, SERoadmapPlanInvalidWaves),
            ("waves", [CountEntry(key="T1.01", count=0)], SERoadmapPlanInvalidWaves),
            ("waves", [CountEntry(key="K01", count=1)], SERoadmapPlanInvalidWaves),
            (
                "waves",
                [CountEntry(key="T1.01", count=1), CountEntry(key="T1.01", count=2)],
                SERoadmapPlanInvalidWaves,
            ),
            ("schedules", None, SERoadmapPlanInvalidSchedules),
            ("schedules", [], SERoadmapPlanInvalidSchedules),
            ("schedules", "k2", SERoadmapPlanInvalidSchedules),
            ("schedules", [5], SERoadmapPlanInvalidSchedules),
            ("unlocked", None, SERoadmapPlanInvalidUnlocked),
            ("unlocked", "k2", SERoadmapPlanInvalidUnlocked),
            ("unlocked", 5, SERoadmapPlanInvalidUnlocked),
            ("calendar", None, SERoadmapPlanInvalidCalendar),
            ("calendar", [], SERoadmapPlanInvalidCalendar),
            ("calendar", "2026-12-29", SERoadmapPlanInvalidCalendar),
            ("calendar", ["29/12/2026"], SERoadmapPlanInvalidCalendar),
            ("calendar", ["2026-13-01"], SERoadmapPlanInvalidCalendar),
            ("calendar", [5], SERoadmapPlanInvalidCalendar),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            RoadmapPlan.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("merged", ["T9.99"]),
            ("software", ["T1.01", "T9.99"]),
            ("field", ["T9.99"]),
            ("critical", ["T9.99"]),
            ("areas", {"T9.99": ["src/a/"]}),
            ("ranks_h", {"T9.99": 1.0}),
            ("waves", {"T9.99": 1}),
        ],
    )
    def test_a_ticket_the_graph_does_not_hold_is_refused(self, field: str, value: JsonValue) -> None:
        with pytest.raises(SERoadmapPlanUnknownTicket):
            RoadmapPlan.model_validate({**valid_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RoadmapPlan.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        plan = RoadmapPlan.model_validate(
            {**valid_data(), "merged": ["T1.01"], "ranks_h": {"T1.01": 2.25}, "waves": {"T1.01": 1}}
        )

        assert RoadmapPlan.model_validate(plan.model_dump()) == plan
        assert RoadmapPlan.model_validate_json(plan.model_dump_json()) == plan

    def test_the_model_is_frozen(self) -> None:
        plan = RoadmapPlan.model_validate(valid_data())

        with pytest.raises(ValidationError):
            plan.merged = []

    @pytest.mark.parametrize(
        "exception",
        [
            SERoadmapPlanInvalidAreas,
            SERoadmapPlanInvalidAsOf,
            SERoadmapPlanInvalidCalendar,
            SERoadmapPlanInvalidGraph,
            SERoadmapPlanInvalidPhases,
            SERoadmapPlanInvalidRanksH,
            SERoadmapPlanInvalidRows,
            SERoadmapPlanInvalidSchedules,
            SERoadmapPlanInvalidTickets,
            SERoadmapPlanInvalidUnlocked,
            SERoadmapPlanInvalidWaves,
            SERoadmapPlanUnknownTicket,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRoadmapPlanException)
        assert issubclass(SEInvalidRoadmapPlanException, SEInvalidModelException)

    def test_the_mappings_and_the_lists_of_entries_give_equal_models(self) -> None:
        mapping = RoadmapPlan.model_validate(
            {
                **valid_data(),
                "areas": {"T1.01": [" src/a/ "]},
                "ranks_h": {"T1.01": 2},
                "waves": {"T1.01": 1},
            }
        )

        models = RoadmapPlan.model_validate(
            {
                **valid_data(),
                "areas": [ListEntry(key="T1.01", values=["src/a/"])],
                "ranks_h": [HourEntry(key="T1.01", hours_h=2.0)],
                "waves": [CountEntry(key="T1.01", count=1)],
            }
        )
        mappings = RoadmapPlan.model_validate(
            {
                **valid_data(),
                "areas": [{"key": "T1.01", "values": ["src/a/"]}],
                "ranks_h": [{"key": "T1.01", "hours_h": 2.0}],
                "waves": [{"key": "T1.01", "count": 1}],
            }
        )

        assert models == mapping
        assert mappings == mapping

    def test_the_dumps_write_the_mappings_of_before(self) -> None:
        plan = RoadmapPlan.model_validate(
            {
                **valid_data(),
                "areas": {"T1.02": ["src/b/"], "T1.01": ["src/a/"]},
                "ranks_h": {"T1.02": 1.5, "T1.01": 2},
                "waves": {"T1.02": 2, "T1.01": 1},
            }
        )
        expected = {
            "areas": {"T1.02": ["src/b/"], "T1.01": ["src/a/"]},
            "ranks_h": {"T1.02": 1.5, "T1.01": 2.0},
            "waves": {"T1.02": 2, "T1.01": 1},
        }
        fields = {"areas", "ranks_h", "waves"}

        assert plan.model_dump(include=fields) == expected
        assert plan.model_dump(mode="json", by_alias=True, include=fields) == expected
        assert plan.model_dump_json(by_alias=True, include=fields) == (
            '{"areas":{"T1.02":["src/b/"],"T1.01":["src/a/"]},'
            '"ranks_h":{"T1.02":1.5,"T1.01":2.0},"waves":{"T1.02":2,"T1.01":1}}'
        )
