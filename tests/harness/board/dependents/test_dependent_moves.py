from __future__ import annotations

# Standard library imports
from typing import Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.github.board.dependents.dependent_moves import DependentMoves
from bootstrap_harness.models.json_types import JsonTypes


class TestDependentMoves:
    DEPS: Dict[str, List[str]] = {
        "T1.01": [],
        "T1.02": ["T1.01"],
        "T1.03": ["T1.01"],
        "T1.04": ["T1.01", "T1.05"],
        "T1.05": [],
        "T2.01": ["T1.05"],
    }
    EPICS: Dict[str, str] = {
        "T1.01": "E1.1",
        "T1.02": "E1.2",
        "T1.03": "E1.3",
        "T1.04": "",
        "T1.05": "E1.5",
        "T2.01": "E2.1",
    }
    PHASES: Dict[str, str] = {"T1.01": "P0", "T1.02": "P1", "T1.03": "P1", "T1.04": "P1", "T1.05": "P1", "T2.01": "P2"}

    def _graph(self) -> JsonTypes.Object:
        tickets: JsonTypes.Object = {
            ident: {"deps": list(deps), "external": [], "area": "x", "size": "S"} for ident, deps in self.DEPS.items()
        }
        return {"tickets": tickets}

    def _moves(self) -> DependentMoves:
        rows = [{"id": ident, "epic": self.EPICS[ident], "phase": self.PHASES[ident]} for ident in self.DEPS]
        return DependentMoves(self._graph(), rows)

    def test_the_tickets_waiting_on_a_ticket_come_in_roadmap_order(self) -> None:
        assert self._moves().dependents("T1.01") == ["T1.02", "T1.03", "T1.04"]

    @pytest.mark.parametrize("ticket", ["T2.01", "T9.99"])
    def test_a_ticket_nothing_waits_on_or_an_unknown_one_has_no_dependents(self, ticket: str) -> None:
        assert self._moves().dependents(ticket) == []

    def test_a_done_move_makes_the_ready_backlog_dependents_ready_in_roadmap_order(self) -> None:
        statuses = {"T1.02": "ready", "T1.03": "ready"}
        columns = {"T1.02": "backlog", "T1.03": "backlog"}
        result = self._moves().moves("T1.01", "done", statuses, columns)
        assert result[:2] == [("T1.02", "ready"), ("T1.03", "ready")]

    def test_a_dependent_still_blocked_by_another_prerequisite_is_left_out(self) -> None:
        statuses = {"T1.02": "ready", "T1.03": "ready", "T1.04": "backlog"}
        columns = {"T1.02": "backlog", "T1.03": "backlog", "T1.04": "backlog"}
        result = self._moves().moves("T1.01", "done", statuses, columns)
        assert [ident for ident, _ in result if ident.startswith("T")] == ["T1.02", "T1.03"]

    @pytest.mark.parametrize("status", ["planned", "running", "review", "ready", "backlog"])
    def test_a_move_to_another_column_than_done_moves_nothing_else(self, status: str) -> None:
        statuses = {"T1.02": "ready", "T1.03": "ready"}
        columns = {"T1.02": "backlog", "T1.03": "backlog"}
        assert self._moves().moves("T1.01", status, statuses, columns) == []

    @pytest.mark.parametrize("cached", ["running", "planned", "ready", None])
    def test_a_dependent_cached_in_another_column_or_in_none_is_left_alone(self, cached: str) -> None:
        statuses = {"T1.02": "ready", "T1.03": "ready"}
        columns = {"T1.03": "backlog"}
        if cached is not None:
            columns["T1.02"] = cached
        result = self._moves().moves("T1.01", "done", statuses, columns)
        assert [ident for ident, _ in result if ident.startswith("T")] == ["T1.03"]

    def test_each_moved_dependents_epic_then_phase_follows_once(self) -> None:
        statuses = {"T1.02": "ready", "T1.03": "ready", "E1.2": "ready", "E1.3": "ready", "P1": "running"}
        columns = {"T1.02": "backlog", "T1.03": "backlog", "E1.2": "backlog", "E1.3": "backlog", "P1": "ready"}
        result = self._moves().moves("T1.01", "done", statuses, columns)
        assert result == [
            ("T1.02", "ready"),
            ("T1.03", "ready"),
            ("E1.2", "ready"),
            ("E1.3", "ready"),
            ("P1", "running"),
        ]

    @pytest.mark.parametrize(
        ("statuses", "columns", "expected"),
        [
            (
                {"T1.02": "ready", "E1.2": "ready", "P1": "ready"},
                {"T1.02": "backlog", "E1.2": "ready", "P1": "backlog"},
                [("T1.02", "ready"), ("P1", "ready")],
            ),
            (
                {"T1.02": "ready", "E1.2": "ready"},
                {"T1.02": "backlog", "E1.2": "backlog"},
                [("T1.02", "ready"), ("E1.2", "ready")],
            ),
            (
                {"T1.02": "ready", "E1.1": "done", "P0": "done"},
                {"T1.02": "backlog"},
                [("T1.02", "ready")],
            ),
        ],
    )
    def test_a_parent_already_cached_missing_or_the_moved_tickets_own_is_left_out(
        self,
        statuses: Dict[str, str],
        columns: Dict[str, str],
        expected: List[Tuple[str, str]],
    ) -> None:
        assert self._moves().moves("T1.01", "done", statuses, columns) == expected

    def test_an_empty_epic_adds_no_parent_move(self) -> None:
        statuses = {"T1.04": "ready", "": "ready", "P1": "ready"}
        columns = {"T1.04": "backlog"}
        result = self._moves().moves("T1.01", "done", statuses, columns)
        assert result == [("T1.04", "ready"), ("P1", "ready")]

    def test_a_ticket_that_blocks_nothing_moves_nothing(self) -> None:
        assert self._moves().moves("T2.01", "done", {"T1.02": "ready"}, {"T1.02": "backlog"}) == []
