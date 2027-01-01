from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import pytest

from hscaffold.model.module.ticket.schedule.scenario.scenario import GraphScenario
from hscaffold.model.module.ticket.schedule.timeline.timeline import ScenarioSchedule
from hscaffold.module.ticket.schedule.lane.lane import LaneSchedule


class TestLaneSchedule:
    @staticmethod
    def _simulate(
        tickets: List[Tuple[str, str, float, float]],
        lanes: int,
        deps: Optional[Dict[str, List[str]]] = None,
        review_factor: float = 1.0,
        lock: bool = True,
    ) -> ScenarioSchedule:
        software = [ticket for ticket, _, _, _ in tickets]
        needs = {ticket: (deps or {}).get(ticket, []) for ticket in software}
        areas = {ticket: [area] for ticket, area, _, _ in tickets}
        agent_h = {ticket: agent for ticket, _, agent, _ in tickets}
        review_h = {ticket: review for ticket, _, _, review in tickets}
        scenario = GraphScenario(name="sample", lanes=lanes, review_factor=review_factor)
        return LaneSchedule().simulate(software, needs, areas, agent_h, review_h, scenario, lock)

    def test_tickets_on_one_lane_run_one_after_another(self) -> None:
        schedule = self._simulate([("T0.01", "a", 2.0, 1.0), ("T0.02", "b", 3.0, 2.0)], lanes=1)

        assert {entry.key: entry.hours_h for entry in schedule.starts_h} == {"T0.01": 0.0, "T0.02": 3.0}
        assert {entry.key: entry.hours_h for entry in schedule.ends_h} == {"T0.01": 3.0, "T0.02": 8.0}

    def test_tickets_on_separate_areas_run_together_on_two_lanes(self) -> None:
        schedule = self._simulate([("T0.01", "a", 2.0, 1.0), ("T0.02", "b", 3.0, 2.0)], lanes=2)

        assert {entry.key: entry.hours_h for entry in schedule.starts_h} == {"T0.01": 0.0, "T0.02": 0.0}
        assert {entry.key: entry.hours_h for entry in schedule.ends_h} == {"T0.01": 3.0, "T0.02": 5.0}

    @pytest.mark.parametrize(
        ("first_area", "second_area"),
        [("src/a", "src/a"), ("src/a", "src/a/b"), ("src/a/b", "src/a"), ("*", "src/a"), ("src/a", "*")],
    )
    def test_two_tickets_sharing_an_area_do_not_run_together(self, first_area: str, second_area: str) -> None:
        schedule = self._simulate([("T0.01", first_area, 2.0, 1.0), ("T0.02", second_area, 3.0, 2.0)], lanes=2)

        assert {entry.key: entry.hours_h for entry in schedule.starts_h} == {"T0.01": 0.0, "T0.02": 3.0}
        assert {entry.key: entry.hours_h for entry in schedule.ends_h} == {"T0.01": 3.0, "T0.02": 8.0}

    def test_without_the_lock_two_tickets_sharing_an_area_run_together(self) -> None:
        schedule = self._simulate([("T0.01", "a", 2.0, 1.0), ("T0.02", "a", 3.0, 2.0)], lanes=2, lock=False)

        assert {entry.key: entry.hours_h for entry in schedule.starts_h} == {"T0.01": 0.0, "T0.02": 0.0}
        assert {entry.key: entry.hours_h for entry in schedule.ends_h} == {"T0.01": 3.0, "T0.02": 5.0}

    def test_a_ticket_waits_for_its_prerequisites(self) -> None:
        tickets = [("T0.01", "a", 2.0, 1.0), ("T0.02", "b", 3.0, 2.0), ("T0.03", "c", 1.0, 1.0)]

        schedule = self._simulate(tickets, lanes=2, deps={"T0.02": ["T0.01"]})

        assert {entry.key: entry.hours_h for entry in schedule.starts_h} == {"T0.01": 0.0, "T0.02": 3.0, "T0.03": 0.0}
        assert {entry.key: entry.hours_h for entry in schedule.ends_h} == {"T0.01": 3.0, "T0.02": 8.0, "T0.03": 2.0}

    def test_a_ticket_waits_for_a_free_lane_until_a_ticket_is_merged(self) -> None:
        tickets = [("T0.01", "a", 2.0, 1.0), ("T0.02", "b", 2.0, 1.0), ("T0.03", "c", 2.0, 1.0)]

        schedule = self._simulate(tickets, lanes=2)

        assert {entry.key: entry.hours_h for entry in schedule.starts_h} == {"T0.01": 0.0, "T0.02": 0.0, "T0.03": 3.0}
        assert {entry.key: entry.hours_h for entry in schedule.ends_h} == {"T0.01": 3.0, "T0.02": 4.0, "T0.03": 6.0}

    def test_a_ticket_skipped_for_its_area_does_not_hold_back_the_next_one(self) -> None:
        tickets = [("T0.01", "a", 2.0, 1.0), ("T0.02", "a", 2.0, 1.0), ("T0.03", "b", 5.0, 1.0)]

        schedule = self._simulate(tickets, lanes=2)

        assert {entry.key: entry.hours_h for entry in schedule.starts_h} == {"T0.01": 0.0, "T0.02": 3.0, "T0.03": 0.0}
        assert {entry.key: entry.hours_h for entry in schedule.ends_h} == {"T0.01": 3.0, "T0.02": 6.0, "T0.03": 7.0}

    @pytest.mark.parametrize(
        ("order", "expected"),
        [
            (["T0.01", "T0.02"], {"T0.01": 5.0, "T0.02": 8.0}),
            (["T0.02", "T0.01"], {"T0.01": 8.0, "T0.02": 5.0}),
        ],
    )
    def test_one_reviewer_reviews_the_tickets_one_after_another_in_priority_order(
        self, order: List[str], expected: Dict[str, float]
    ) -> None:
        areas = {"T0.01": "a", "T0.02": "b"}

        schedule = self._simulate([(ticket, areas[ticket], 2.0, 3.0) for ticket in order], lanes=2)

        assert {entry.key: entry.hours_h for entry in schedule.ends_h} == expected

    def test_the_waiting_ticket_of_highest_priority_is_reviewed_first_even_if_it_arrived_later(self) -> None:
        tickets = [("T0.03", "c", 1.0, 5.0), ("T0.01", "a", 3.0, 5.0), ("T0.02", "b", 2.0, 5.0)]

        schedule = self._simulate(tickets, lanes=3)

        assert {entry.key: entry.hours_h for entry in schedule.ends_h} == {"T0.03": 6.0, "T0.01": 11.0, "T0.02": 16.0}

    @pytest.mark.parametrize(("review_factor", "expected"), [(1.0, 6.0), (0.5, 4.0)])
    def test_the_review_factor_scales_the_review_time(self, review_factor: float, expected: float) -> None:
        schedule = self._simulate([("T0.01", "a", 2.0, 4.0)], lanes=1, review_factor=review_factor)

        assert {entry.key: entry.hours_h for entry in schedule.ends_h} == {"T0.01": expected}

    def test_the_schedule_carries_its_scenario(self) -> None:
        schedule = self._simulate([("T0.01", "a", 2.0, 1.0)], lanes=3, review_factor=0.5)

        assert (schedule.name, schedule.lanes, schedule.review_factor) == ("sample", 3, 0.5)

    def test_no_software_ticket_gives_an_empty_schedule(self) -> None:
        schedule = self._simulate([], lanes=2)

        assert {entry.key: entry.hours_h for entry in schedule.starts_h} == {}
        assert {entry.key: entry.hours_h for entry in schedule.ends_h} == {}

    def test_the_same_input_gives_the_same_schedule(self) -> None:
        tickets = [("T0.01", "a", 2.0, 1.0), ("T0.02", "a", 2.0, 1.0), ("T0.03", "b", 5.0, 1.0)]

        assert self._simulate(tickets, lanes=2) == self._simulate(tickets, lanes=2)
