from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.sync.state.state import TicketStates


class TestTicketStates:
    def _recompute(self, root: Path, register: BoardRegister, cache: BoardCache) -> BoardCache:
        return asyncio.run(TicketStates(root, "develop").recompute(register, cache))

    def _columns(
        self, root: Path, register: BoardRegister, cache: Optional[BoardCache] = None
    ) -> Dict[str, Optional[TicketState]]:
        result = self._recompute(root, register, cache if cache else BoardCache())
        return {item.roadmap_id: result.state_of(item.roadmap_id) for item in register.items}

    @pytest.mark.parametrize(
        ("ticket_id", "state"),
        [
            ("T1.01", TicketState.DONE),
            ("T1.02", TicketState.IN_REVIEW),
            ("T1.03", TicketState.RUNNING),
            ("T1.04", TicketState.PLANNED),
            ("T1.05", TicketState.READY),
            ("T1.06", TicketState.BACKLOG),
            ("T1.07", TicketState.READY),
            ("T1.08", TicketState.BACKLOG),
        ],
    )
    def test_a_ticket_gets_the_column_the_repository_gives_it(
        self, root: Path, register: BoardRegister, ticket_id: str, state: TicketState
    ) -> None:
        assert self._columns(root, register)[ticket_id] is state

    @pytest.mark.parametrize(
        ("parent_id", "state"),
        [("E1.1", TicketState.RUNNING), ("E1.2", TicketState.READY), ("P1", TicketState.RUNNING)],
    )
    def test_an_epic_and_a_phase_follow_their_children(
        self, root: Path, register: BoardRegister, parent_id: str, state: TicketState
    ) -> None:
        assert self._columns(root, register)[parent_id] is state

    def test_the_cache_holds_one_open_entry_per_record_and_no_pending_move(
        self, root: Path, register: BoardRegister
    ) -> None:
        cache = BoardCache().closed_item("T1.05").queued("T1.07", TicketState.RUNNING)
        result = self._recompute(root, register, cache)
        assert sorted(entry.roadmap_id for entry in result.entries) == sorted(
            item.roadmap_id for item in register.items
        )
        assert [entry.closed for entry in result.entries] == [False] * len(register.items)
        assert result.pending == []

    @pytest.mark.parametrize(
        ("ticket_id", "cached", "expected"),
        [
            ("T1.08", TicketState.RUNNING, TicketState.RUNNING),
            ("T1.07", TicketState.IN_REVIEW, TicketState.IN_REVIEW),
            ("T1.02", TicketState.RUNNING, TicketState.IN_REVIEW),
            ("T1.01", TicketState.IN_REVIEW, TicketState.DONE),
            ("T1.01", TicketState.RUNNING, TicketState.DONE),
            ("T1.07", TicketState.PLANNED, TicketState.READY),
            ("T1.08", TicketState.READY, TicketState.BACKLOG),
        ],
    )
    def test_only_a_running_or_in_review_column_is_kept_until_the_merge(
        self, root: Path, register: BoardRegister, ticket_id: str, cached: TicketState, expected: TicketState
    ) -> None:
        cache = BoardCache().moved(ticket_id, cached)
        assert self._columns(root, register, cache)[ticket_id] is expected

    def test_the_tickets_of_the_commits_of_every_branch_are_committed(self, root: Path) -> None:
        assert asyncio.run(TicketStates(root, "develop").committed()) == {"T1.01", "T1.02"}

    @pytest.mark.parametrize(("ticket_id", "planned"), [("T1.04", True), ("T1.05", False)])
    def test_a_ticket_with_a_plan_file_is_planned(self, root: Path, ticket_id: str, planned: bool) -> None:
        assert TicketStates(root, "develop").planned(ticket_id) is planned

    def test_a_folder_that_is_no_checkout_gives_no_ticket_done_in_review_or_running(
        self, tmp_path: Path, register: BoardRegister
    ) -> None:
        bare = tmp_path / "bare"
        bare.mkdir()
        columns = self._columns(bare, register)
        under_way = {TicketState.DONE, TicketState.IN_REVIEW, TicketState.RUNNING}
        assert under_way.isdisjoint(columns.values())
        assert columns["T1.07"] is TicketState.READY
        assert asyncio.run(TicketStates(bare, "develop").committed()) == set()

    def test_a_second_run_on_the_same_inputs_changes_nothing(self, root: Path, register: BoardRegister) -> None:
        first = self._recompute(root, register, BoardCache())
        assert self._recompute(root, register, BoardCache()) == first
        assert self._recompute(root, register, first) == first
