from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.module.ticket.exception import (
    SETicketConfigRefused,
    SETicketIdInvalid,
    SETicketModuleOff,
    SETicketPlanMissing,
    SETicketPlanUnreadable,
    SETicketToolMissing,
)
from tests.module.ticket.done.check.helpers import (
    TICKET_ID,
    a_done_check,
    a_project,
    run_check,
    state,
    worktrees,
    write,
)


class TestDoneCheckRefusal:
    def test_a_missing_tool_is_refused_by_name_and_leaves_no_tree(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        write(root, "src/feature.py", "x = 1\n")
        before = state(root)

        with pytest.raises(SETicketToolMissing) as refusal:
            run_check(a_done_check(root, lint_program="no-such-tool-for-the-done-check"))

        assert "no-such-tool-for-the-done-check" in str(refusal.value)
        assert worktrees(root) == [str(root)]
        assert state(root) == before

    @pytest.mark.parametrize("ticket_id", ["", "1.01", "T1.1", "t1.01", "../T1.01"])
    def test_a_bad_id_is_refused(self, tmp_path: Path, ticket_id: str) -> None:
        root = a_project(tmp_path)

        with pytest.raises(SETicketIdInvalid):
            asyncio.run(a_done_check(root).check(ticket_id))

    def test_a_ticket_without_a_plan_is_refused(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, plan=False)

        with pytest.raises(SETicketPlanMissing):
            run_check(a_done_check(root))

    def test_its_own_files_are_refused_without_a_plan(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, plan=False)

        with pytest.raises(SETicketPlanMissing):
            a_done_check(root).own_files(TICKET_ID)

    def test_a_plan_that_cannot_be_read_is_refused(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, plan=False)
        write(root, f"docs/tickets/{TICKET_ID}/PLAN.md", "# Not a plan\n")

        with pytest.raises(SETicketPlanUnreadable):
            run_check(a_done_check(root))

    def test_a_project_with_the_tickets_module_off_is_refused(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, tickets="false")

        with pytest.raises(SETicketModuleOff):
            run_check(a_done_check(root))

    def test_a_project_without_harness_yaml_is_refused(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, config=False)

        with pytest.raises(SETicketConfigRefused):
            run_check(a_done_check(root))
