from __future__ import annotations

from datetime import date
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.merge.merge import MergedTickets
from hscaffold.model.module.ticket.schedule.plan.plan import RoadmapPlan
from hscaffold.model.module.ticket.schedule.setting.setting import GanttSettings
from hscaffold.module.ticket.schedule.exception import SETicketScheduleRoadmapError
from hscaffold.module.ticket.schedule.plan.plan import ParallelPlanBuilder


class TestParallelPlanBuilder:
    @staticmethod
    def _ticket(size: str, area: str, deps: Optional[List[str]] = None) -> Dict[str, JsonValue]:
        return {"size": size, "area": area, "deps": list(deps or [])}

    @staticmethod
    def _graph(tickets: Dict[str, JsonValue], lanes: Optional[List[JsonValue]] = None) -> TicketGraph:
        return TicketGraph.model_validate(
            {
                "hours": {"agent": {"S": 2.0, "M": 4.0}, "human": {"S": 1.0, "M": 2.0}, "per_day": 6.0},
                "lanes": lanes if lanes is not None else [["serial", 1, 1.0], ["two", 2, 0.5]],
                "tickets": tickets,
            }
        )

    @staticmethod
    def _rows(ids: List[str]) -> List[RoadmapTicketRow]:
        names = {"0": "Foundations", "1": "Core", "2": "Later", "10": "Last"}
        rows = []
        for ticket in ids:
            number = ticket[1:].split(".")[0]
            rows.append(
                RoadmapTicketRow(
                    id=ticket,
                    title=f"Title of {ticket}",
                    phase_title=f"P{number}: {names[number]}",
                    phase_page=f"docs/specs/phases/p{number}.md",
                    sprint="S1",
                    delivers="Something.",
                    where="src/",
                    done_when="It works.",
                )
            )
        return rows

    def _sample(self) -> Dict[str, JsonValue]:
        field = self._ticket("M", "docs", ["T1.01"])
        field["field"] = {"after": "go-live", "start": "2027-02-01", "end": "2027-02-28"}
        return {
            "T0.01": self._ticket("S", "src/a"),
            "T0.02": self._ticket("M", "`./src/b/`"),
            "T0.03": self._ticket("S", "src/a/x", ["T0.01"]),
            "T1.01": self._ticket("M", "src/c", ["T0.03", "T0.02"]),
            "T1.02": field,
        }

    def _schedule(
        self,
        tickets: Dict[str, JsonValue],
        merged: Optional[List[str]] = None,
        settings: Optional[GanttSettings] = None,
        lanes: Optional[List[JsonValue]] = None,
    ) -> RoadmapPlan:
        builder = ParallelPlanBuilder(settings or GanttSettings())
        return builder.schedule(
            self._graph(tickets, lanes),
            self._rows(list(reversed(list(tickets)))),
            MergedTickets(tickets=merged or [], as_of=date(2027, 1, 8)),
        )

    def test_the_software_tickets_are_in_priority_order_and_the_field_ones_apart(self) -> None:
        plan = self._schedule(self._sample())

        assert plan.software == ["T0.01", "T0.02", "T0.03", "T1.01"]
        assert plan.field == ["T1.02"]
        assert plan.merged == []

    def test_the_rank_of_a_ticket_is_the_work_from_it_to_the_end_of_its_longest_chain(self) -> None:
        plan = self._schedule(self._sample())

        assert {entry.key: entry.hours_h for entry in plan.ranks_h} == {
            "T0.01": 12.0,
            "T0.02": 12.0,
            "T0.03": 9.0,
            "T1.01": 6.0,
        }

    def test_the_wave_of_a_ticket_follows_the_latest_wave_it_needs(self) -> None:
        plan = self._schedule(self._sample())

        assert {entry.key: entry.count for entry in plan.waves} == {"T0.01": 1, "T0.02": 1, "T0.03": 2, "T1.01": 3}

    def test_the_critical_path_follows_the_highest_rank_and_then_the_id_order(self) -> None:
        plan = self._schedule(self._sample())

        assert plan.critical == ["T0.01", "T0.03", "T1.01"]

    def test_tickets_of_equal_rank_go_by_phase_number_and_not_by_text(self) -> None:
        tickets: Dict[str, JsonValue] = {"T10.01": self._ticket("S", "a"), "T2.01": self._ticket("S", "b")}

        plan = self._schedule(tickets)

        assert plan.software == ["T2.01", "T10.01"]
        assert plan.critical == ["T2.01"]
        assert [row.id for row in plan.rows] == ["T2.01", "T10.01"]
        assert plan.phases == ["P2 Later", "P10 Last"]

    def test_the_areas_of_every_graph_ticket_are_given(self) -> None:
        plan = self._schedule(self._sample(), merged=["T0.01"])

        assert {entry.key: entry.values for entry in plan.areas} == {
            "T0.01": ["src/a"],
            "T0.02": ["src/b"],
            "T0.03": ["src/a/x"],
            "T1.01": ["src/c"],
            "T1.02": ["docs"],
        }

    def test_merged_tickets_are_left_out_of_the_software_and_listed_as_merged(self) -> None:
        plan = self._schedule(self._sample(), merged=["T0.01", "T9.99"])

        assert plan.merged == ["T0.01"]
        assert plan.software == ["T0.02", "T0.03", "T1.01"]
        assert {entry.key: entry.count for entry in plan.waves} == {"T0.02": 1, "T0.03": 1, "T1.01": 2}
        assert plan.critical == ["T0.02", "T1.01"]
        assert sorted(entry.key for entry in plan.ranks_h) == ["T0.02", "T0.03", "T1.01"]
        assert all(
            sorted(entry.key for entry in schedule.ends_h) == ["T0.02", "T0.03", "T1.01"] for schedule in plan.schedules
        )

    def test_a_merged_field_ticket_is_no_longer_a_field_ticket(self) -> None:
        plan = self._schedule(self._sample(), merged=["T1.02"])

        assert plan.field == []
        assert plan.merged == ["T1.02"]

    def test_every_merged_ticket_leaves_nothing_to_schedule(self) -> None:
        tickets: Dict[str, JsonValue] = {"T0.01": self._ticket("S", "a")}

        plan = self._schedule(tickets, merged=["T0.01"])

        assert plan.software == []
        assert plan.critical == []
        assert plan.waves == []
        assert plan.ranks_h == []
        assert [schedule.ends_h for schedule in plan.schedules] == [[], []]

    def test_one_schedule_is_given_per_scenario_in_graph_order(self) -> None:
        plan = self._schedule(self._sample())

        assert [(s.name, s.lanes, s.review_factor) for s in plan.schedules] == [("serial", 1, 1.0), ("two", 2, 0.5)]
        serial, two = plan.schedules
        assert {entry.key: entry.hours_h for entry in serial.starts_h} == {
            "T0.01": 0.0,
            "T0.02": 3.0,
            "T0.03": 9.0,
            "T1.01": 12.0,
        }
        assert {entry.key: entry.hours_h for entry in serial.ends_h} == {
            "T0.01": 3.0,
            "T0.02": 9.0,
            "T0.03": 12.0,
            "T1.01": 18.0,
        }
        assert {entry.key: entry.hours_h for entry in two.starts_h} == {
            "T0.01": 0.0,
            "T0.02": 0.0,
            "T0.03": 2.5,
            "T1.01": 5.5,
        }
        assert {entry.key: entry.hours_h for entry in two.ends_h} == {
            "T0.01": 2.5,
            "T0.02": 5.0,
            "T0.03": 5.5,
            "T1.01": 10.5,
        }

    def test_the_unlocked_scenario_runs_on_its_own_lanes_at_full_review_time(self) -> None:
        plan = self._schedule(self._sample())

        assert (plan.unlocked.name, plan.unlocked.lanes, plan.unlocked.review_factor) == ("unlocked", 6, 1.0)
        assert {entry.key: entry.hours_h for entry in plan.unlocked.starts_h} == {
            "T0.01": 0.0,
            "T0.02": 0.0,
            "T0.03": 3.0,
            "T1.01": 7.0,
        }
        assert {entry.key: entry.hours_h for entry in plan.unlocked.ends_h} == {
            "T0.01": 3.0,
            "T0.02": 6.0,
            "T0.03": 7.0,
            "T1.01": 13.0,
        }

    def test_the_unlocked_scenario_ignores_the_areas_and_takes_the_lanes_of_the_settings(self) -> None:
        tickets: Dict[str, JsonValue] = {"T0.01": self._ticket("S", "a"), "T0.02": self._ticket("S", "a")}

        plan = self._schedule(
            tickets, settings=GanttSettings.model_validate({"unlocked-lanes": 3}), lanes=[["two", 2, 1.0]]
        )

        assert {entry.key: entry.hours_h for entry in plan.schedules[0].starts_h} == {"T0.01": 0.0, "T0.02": 3.0}
        assert plan.unlocked.lanes == 3
        assert {entry.key: entry.hours_h for entry in plan.unlocked.starts_h} == {"T0.01": 0.0, "T0.02": 0.0}

    def test_the_calendar_starts_on_the_day_of_the_last_merged_ticket(self) -> None:
        plan = self._schedule(self._sample(), settings=GanttSettings.model_validate({"calendar-days": 5}))

        assert plan.as_of == date(2027, 1, 8)
        assert plan.calendar == ["2027-01-08", "2027-01-11", "2027-01-12", "2027-01-13", "2027-01-14"]

    def test_the_phases_are_titled_and_the_rows_are_in_id_order(self) -> None:
        plan = self._schedule(self._sample())

        assert plan.phases == ["P0 Foundations", "P1 Core"]
        assert [row.id for row in plan.rows] == ["T0.01", "T0.02", "T0.03", "T1.01", "T1.02"]
        assert plan.graph == self._graph(self._sample())

    @pytest.mark.parametrize(
        ("graph_ids", "row_ids", "differing"),
        [
            (["T0.01"], ["T0.01", "T0.02"], ["T0.02"]),
            (["T0.01", "T0.02"], ["T0.01"], ["T0.02"]),
            (["T0.01", "T10.01"], ["T0.01", "T2.01"], ["T2.01", "T10.01"]),
        ],
    )
    def test_a_graph_and_phase_pages_naming_different_tickets_are_refused(
        self, graph_ids: List[str], row_ids: List[str], differing: List[str]
    ) -> None:
        graph = self._graph({ticket: self._ticket("S", "a") for ticket in graph_ids})
        merged = MergedTickets(tickets=[], as_of=date(2027, 1, 8))

        with pytest.raises(SETicketScheduleRoadmapError) as raised:
            ParallelPlanBuilder(GanttSettings()).schedule(graph, self._rows(row_ids), merged)

        cause = raised.value.cause
        assert "ticket-graph.json" in cause
        assert "phase page" in cause
        assert "T0.01" not in cause
        positions = [cause.index(ticket) for ticket in differing]
        assert positions == sorted(positions)
