from __future__ import annotations

from datetime import date
from typing import Dict, List, Optional, Tuple, Union

import pytest

from hscaffold.model.module.ticket.schedule.graph.graph import TicketGraph
from hscaffold.model.module.ticket.schedule.merge.merge import MergedTickets
from hscaffold.model.module.ticket.schedule.pilot.pilot import Pilot
from hscaffold.model.module.ticket.schedule.setting.setting import GanttSettings
from hscaffold.module.ticket.schedule.exception import SETicketSchedulePhaseError
from hscaffold.module.ticket.schedule.pilot.pilot import PilotFinder


class TestPilotFinder:
    KINDS: List[Dict[str, str]] = [
        {"kind": "service", "label": "🐳 service image", "pattern": r"^backend/"},
        {"kind": "package", "label": "📦 front-end package", "pattern": r"^frontend/packages"},
        {"kind": "front-end", "label": "🖥️ front end", "pattern": r"^frontend/"},
    ]

    def _finder(self) -> PilotFinder:
        return PilotFinder(GanttSettings.model_validate({"area-kinds": self.KINDS}))

    def _graph(self, tickets: Dict[str, Union[str, Tuple[str, List[str]]]]) -> TicketGraph:
        nodes = {}
        for ticket, value in tickets.items():
            area, deps = (value, []) if isinstance(value, str) else value
            nodes[ticket] = {"area": area, "deps": deps, "size": "S"}
        return TicketGraph.model_validate(
            {
                "hours": {"agent": {"S": 1.0}, "human": {"S": 0.5}, "per_day": 8.0},
                "lanes": [["k2", 2, 1.0]],
                "tickets": nodes,
            }
        )

    def _pilots(
        self,
        tickets: Dict[str, Union[str, Tuple[str, List[str]]]],
        merged: Optional[List[str]] = None,
        phase: str = "P1",
    ) -> List[Pilot]:
        found = MergedTickets(tickets=merged or [], as_of=date(2026, 1, 2))
        return self._finder().pilots(phase, self._graph(tickets), found)

    def _front_end(self, pilot: str, others: Optional[List[str]] = None, areas: Optional[List[str]] = None) -> Pilot:
        return Pilot(
            kind="front-end",
            label="🖥️ front end",
            pilot=pilot,
            areas=areas or ["frontend/app"],
            others=others or [],
        )

    def test_a_ticket_on_a_new_front_end_is_the_pilot_of_its_kind(self) -> None:
        found = self._pilots({"T0.01": "backend/api", "T1.01": "frontend/app"})

        assert found == [self._front_end("T1.01")]

    def test_an_area_an_earlier_phase_names_is_not_new(self) -> None:
        assert self._pilots({"T0.01": "frontend/app", "T1.01": "frontend/app"}) == []

    def test_an_area_a_later_phase_names_is_still_new(self) -> None:
        found = self._pilots({"T1.01": "frontend/app", "T2.01": "frontend/app"})

        assert found == [self._front_end("T1.01")]

    def test_an_area_of_no_kind_has_no_pilot(self) -> None:
        assert self._pilots({"T1.01": "docs"}) == []

    def test_the_holder_with_the_shallowest_chain_of_prerequisites_wins(self) -> None:
        found = self._pilots(
            {
                "T1.01": ("frontend/app", ["T1.02"]),
                "T1.02": "docs",
                "T1.03": "frontend/app",
            }
        )

        assert found == [self._front_end("T1.03", others=["T1.01"])]

    def test_the_depth_is_the_longest_chain_of_the_prerequisites(self) -> None:
        found = self._pilots(
            {
                "T1.01": ("frontend/app", ["T1.03", "T1.04"]),
                "T1.02": ("frontend/app", ["T1.03"]),
                "T1.03": "docs",
                "T1.04": ("docs", ["T1.03"]),
            }
        )

        assert found == [self._front_end("T1.02", others=["T1.01"])]

    def test_a_prerequisite_of_an_earlier_phase_does_not_count_in_the_depth(self) -> None:
        found = self._pilots(
            {
                "T0.01": "docs",
                "T0.02": ("docs", ["T0.01"]),
                "T1.01": ("frontend/app", ["T0.02"]),
                "T1.02": "frontend/app",
            }
        )

        assert found == [self._front_end("T1.01", others=["T1.02"])]

    def test_at_equal_depth_the_holder_with_the_fewest_areas_wins(self) -> None:
        found = self._pilots({"T1.01": "frontend/app, docs", "T1.02": "frontend/app"})

        assert found == [self._front_end("T1.02", others=["T1.01"])]

    def test_at_equal_depth_and_areas_the_lowest_id_wins_and_the_others_are_in_id_order(self) -> None:
        found = self._pilots({"T1.10": "frontend/app", "T1.03": "frontend/app", "T1.02": "frontend/app"})

        assert found == [self._front_end("T1.02", others=["T1.03", "T1.10"])]

    def test_the_areas_of_a_kind_are_those_of_all_its_holders_sorted(self) -> None:
        found = self._pilots({"T1.01": "frontend/web", "T1.02": "frontend/app"})

        assert found == [self._front_end("T1.01", others=["T1.02"], areas=["frontend/app", "frontend/web"])]

    def test_each_kind_has_its_pilot_in_kind_order(self) -> None:
        found = self._pilots({"T1.01": "backend/api", "T1.02": "frontend/app", "T1.03": "frontend/packages/ui"})

        assert [(pilot.kind, pilot.pilot) for pilot in found] == [
            ("front-end", "T1.02"),
            ("package", "T1.03"),
            ("service", "T1.01"),
        ]

    def test_a_kind_with_a_merged_holder_is_left_out(self) -> None:
        found = self._pilots(
            {"T1.01": "frontend/app", "T1.02": "frontend/app", "T1.03": "backend/api"},
            merged=["T1.02"],
        )

        assert [pilot.kind for pilot in found] == ["service"]

    @pytest.mark.parametrize("phase", ["1", "p1", "P1.1", "P", "", "P9"])
    def test_a_phase_not_written_as_one_or_without_tickets_is_refused(self, phase: str) -> None:
        with pytest.raises(SETicketSchedulePhaseError):
            self._pilots({"T1.01": "frontend/app"}, phase=phase)

    def test_no_pilot_left_is_said(self) -> None:
        assert self._finder().text("P1", []) == (
            "no pilot left: every kind of new area of P1 is rehearsed, start the rest of the phase."
        )

    def test_the_pilots_are_written_one_per_line(self) -> None:
        pilots = [
            self._front_end("T1.01", others=["T1.02", "T1.03"], areas=["frontend/app", "frontend/web"]),
            Pilot(kind="service", label="🐳 service image", pilot="T1.04", areas=["backend/api"]),
        ]

        assert self._finder().text("P1", pilots) == "\n".join(
            [
                "🧱 Pilots of P1: run them first, alone, fix the harness gaps they meet, then start the rest.",
                "T1.01 · 🖥️ front end · frontend/app, frontend/web · then 2 other(s) of that kind",
                "T1.04 · 🐳 service image · backend/api · then 0 other(s) of that kind",
            ]
        )
