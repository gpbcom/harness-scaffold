from __future__ import annotations

from datetime import date
from typing import List

import pytest

from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.plan.plan import RoadmapPlan
from hscaffold.model.module.ticket.schedule.timeline.timeline import ScenarioSchedule
from hscaffold.module.ticket.schedule.day.day import WorkingDays


class TestWorkingDays:
    @staticmethod
    def _plan(calendar: List[str]) -> RoadmapPlan:
        graph = TicketGraph.model_validate(
            {
                "hours": {"agent": {"S": 1.0}, "human": {"S": 1.0}, "per_day": 6.0},
                "lanes": [["one", 1, 1.0]],
                "tickets": {"T0.01": {"size": "S"}},
            }
        )
        return RoadmapPlan(
            as_of=date(2027, 1, 4),
            graph=graph,
            rows=[
                RoadmapTicketRow(
                    id="T0.01",
                    title="Title",
                    phase_title="P0: Foundations",
                    phase_page="docs/specs/phases/p0.md",
                    sprint="S1",
                    delivers="Something.",
                    where="src/",
                    done_when="It works.",
                )
            ],
            phases=["P0 Foundations"],
            merged=[],
            software=[],
            field=[],
            critical=[],
            areas={},
            ranks_h={},
            waves={},
            schedules=[ScenarioSchedule(name="one", lanes=1, review_factor=1.0)],
            unlocked=ScenarioSchedule(name="unlocked", lanes=6, review_factor=1.0),
            calendar=calendar,
        )

    @pytest.mark.parametrize(
        ("start", "count", "expected"),
        [
            (date(2027, 1, 4), 3, ["2027-01-04", "2027-01-05", "2027-01-06"]),
            (
                date(2027, 1, 4),
                7,
                [
                    "2027-01-04",
                    "2027-01-05",
                    "2027-01-06",
                    "2027-01-07",
                    "2027-01-08",
                    "2027-01-11",
                    "2027-01-12",
                ],
            ),
            (date(2027, 1, 8), 2, ["2027-01-08", "2027-01-11"]),
            (date(2027, 1, 9), 1, ["2027-01-11"]),
            (date(2027, 1, 10), 2, ["2027-01-11", "2027-01-12"]),
            (date(2026, 12, 31), 3, ["2026-12-31", "2027-01-01", "2027-01-04"]),
        ],
    )
    def test_the_working_days_run_from_monday_to_friday_from_the_start(
        self, start: date, count: int, expected: List[str]
    ) -> None:
        assert WorkingDays().days(start, count) == expected

    def test_no_day_is_given_for_a_count_of_zero(self) -> None:
        assert WorkingDays().days(date(2027, 1, 4), 0) == []

    @pytest.mark.parametrize(
        ("hours", "expected"),
        [
            (0.0, "2027-01-04"),
            (5.9, "2027-01-04"),
            (6.0, "2027-01-05"),
            (5.9999999, "2027-01-05"),
            (11.5, "2027-01-05"),
            (12.0, "2027-01-06"),
            (1000.0, "2027-01-06"),
        ],
    )
    def test_an_hour_falls_on_the_working_day_it_is_worked_on(self, hours: float, expected: str) -> None:
        plan = self._plan(["2027-01-04", "2027-01-05", "2027-01-06"])

        assert WorkingDays().day(plan, hours) == expected
