from __future__ import annotations

# Standard library imports
from itertools import product
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.module.board.column.parent.parent import ParentColumn

BACKLOG = TicketState.BACKLOG
READY = TicketState.READY
PLANNED = TicketState.PLANNED
RUNNING = TicketState.RUNNING
IN_REVIEW = TicketState.IN_REVIEW
DONE = TicketState.DONE
WAITING = [list(children) for size in (1, 2, 3) for children in product((BACKLOG, READY), repeat=size)]


class TestParentColumn:
    def test_a_parent_without_children_is_in_the_backlog(self) -> None:
        assert ParentColumn().state([]) == BACKLOG

    @pytest.mark.parametrize("children", [[DONE], [DONE, DONE, DONE]])
    def test_a_parent_whose_children_are_all_done_is_done(self, children: List[TicketState]) -> None:
        assert ParentColumn().state(children) == DONE

    @pytest.mark.parametrize(
        "children",
        [
            [PLANNED],
            [RUNNING],
            [IN_REVIEW],
            [BACKLOG, PLANNED],
            [READY, RUNNING],
            [DONE, IN_REVIEW],
        ],
    )
    def test_a_parent_with_a_child_under_way_is_running(self, children: List[TicketState]) -> None:
        assert ParentColumn().state(children) == RUNNING

    @pytest.mark.parametrize("children", [[DONE, BACKLOG], [BACKLOG, DONE, DONE], [DONE, READY]])
    def test_a_parent_with_some_children_done_is_running(self, children: List[TicketState]) -> None:
        assert ParentColumn().state(children) == RUNNING

    @pytest.mark.parametrize("children", [[READY], [BACKLOG, READY, BACKLOG], [READY, READY]])
    def test_a_parent_with_a_child_that_can_start_is_ready(self, children: List[TicketState]) -> None:
        assert ParentColumn().state(children) == READY

    @pytest.mark.parametrize("children", [[BACKLOG], [BACKLOG, BACKLOG, BACKLOG]])
    def test_a_parent_whose_children_are_all_in_the_backlog_is_in_the_backlog(
        self, children: List[TicketState]
    ) -> None:
        assert ParentColumn().state(children) == BACKLOG

    @pytest.mark.parametrize("children", WAITING)
    def test_a_parent_whose_children_only_wait_is_never_running(self, children: List[TicketState]) -> None:
        assert ParentColumn().state(children) != RUNNING
