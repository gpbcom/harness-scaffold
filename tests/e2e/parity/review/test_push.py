from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, Dict, List, Tuple, Type

import pytest

from hscaffold.core.exception import SEException
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.push.approval.exception import SETicketPushAwaiting, SETicketPushRefused
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate
from hscaffold.module.ticket.verdict.verdict import VerdictFile
from tests.module.ticket.finish.finish.helpers import BRANCH, a_finish, a_stand_in, committed_files, origin_of
from tests.module.ticket.run.helpers import TICKET, a_console, a_ticket_run, git


class TestPushParity:
    def _plan(self, root: Path) -> TicketPlanFile:
        return TicketPlanFile(root / "docs" / "tickets" / TICKET)

    def test_a_complete_run_ends_awaiting_the_code_review_and_commits_nothing(
        self, tmp_path: Path, run_project: Path, run_tasks: List[PlanTask]
    ) -> None:
        """Proves the parity row of ``TKT-18``."""
        head = git(run_project, "rev-parse", "HEAD")
        _, run = a_ticket_run(run_project, tmp_path / "stand-in", run_tasks)
        asyncio.run(run.execute())
        assert self._plan(run_project).push() == "AWAITING CODE REVIEW"
        assert git(run_project, "rev-parse", "HEAD") == head
        assert git(run_project, "diff", "--cached", "--name-only") == ""

    def test_the_run_after_the_approval_skips_the_waves_and_the_review(
        self, tmp_path: Path, run_project: Path, run_tasks: List[PlanTask]
    ) -> None:
        """Proves the parity row of ``TKT-18``."""
        _, first = a_ticket_run(run_project, tmp_path / "first", run_tasks)
        asyncio.run(first.execute())
        plan = self._plan(run_project)
        plan.write_push(plan.push_approved_line())
        adapter, second = a_ticket_run(run_project, tmp_path / "second", run_tasks)
        asyncio.run(second.execute())
        assert second.push_approved
        assert adapter.runs() == []

    def test_an_approval_written_before_every_task_is_integrated_does_not_count(
        self, tmp_path: Path, run_project: Path, run_tasks: List[PlanTask]
    ) -> None:
        """Proves the parity row of ``TKT-18``."""
        plan = self._plan(run_project)
        plan.write_push(plan.push_approved_line())
        _, run = a_ticket_run(run_project, tmp_path / "stand-in", run_tasks)
        asyncio.run(run.execute())
        assert not run.push_approved
        assert plan.push() == "AWAITING CODE REVIEW"

    @pytest.mark.parametrize(
        ("approved", "environment", "refusal"),
        [
            (False, {}, SETicketPushAwaiting),
            (True, {PushApprovalGate.AGENT_VARIABLE: "1"}, SETicketPushRefused),
        ],
    )
    def test_nothing_is_committed_or_pushed_without_the_approval_of_a_person(
        self,
        finish_project: Callable[[], Tuple[Path, HarnessConfig]],
        approved: bool,
        environment: Dict[str, str],
        refusal: Type[SEException],
    ) -> None:
        """Proves the parity row of ``TKT-18``."""
        root, config = finish_project()
        if not approved:
            plan = self._plan(root)
            plan.write_push(plan.push_awaiting_line())
        host = a_stand_in(root, config)
        head = git(root, "rev-parse", "HEAD")
        with pytest.raises(refusal):
            asyncio.run(a_finish(root, host, a_console(environment)).execute())
        assert git(root, "rev-parse", "HEAD") == head
        assert git(root, "branch", "--list", BRANCH) == ""
        assert host.pushes == []

    def test_the_approved_code_is_committed_once_and_pushed(
        self, finish_project: Callable[[], Tuple[Path, HarnessConfig]]
    ) -> None:
        """Proves the parity row of ``TKT-18``."""
        root, config = finish_project()
        asyncio.run(a_finish(root, a_stand_in(root, config)).execute())
        assert "src/new.py" in committed_files(root, BRANCH)
        assert git(root, "rev-list", "--count", "origin/develop.." + BRANCH) == "1"
        assert git(origin_of(root), "rev-parse", BRANCH) == git(root, "rev-parse", BRANCH)

    @pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="The engine lacks a done check of the approved code before commit."
    )
    def test_the_approved_code_is_checked_again_before_it_is_committed(
        self, finish_project: Callable[[], Tuple[Path, HarnessConfig]]
    ) -> None:
        """Proves the parity row of ``TKT-18``."""
        root, config = finish_project()
        (root / "src" / "new.py").write_text("NEW = 2\n", encoding="utf-8")
        asyncio.run(a_finish(root, a_stand_in(root, config)).execute())
        assert VerdictFile(root / ".git", TICKET).exists()
