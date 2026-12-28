from __future__ import annotations

import asyncio
import contextlib
from pathlib import Path
from typing import Callable, Dict, List, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.core.exception import SEException
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.review.exception import SETicketReviewBlocked
from hscaffold.module.ticket.review.review import TicketReview
from tests.module.ticket.finish.finish.helpers import BRANCH, a_finish, a_stand_in
from tests.module.ticket.review.review.helpers import (
    a_finding,
    a_review,
    approval,
    changes,
    record_file,
    ticket_folder,
)
from tests.module.ticket.run.helpers import TICKET, a_blocking_answer, a_ticket_run, git


class TestReviewParity:
    def test_only_blocking_findings_are_fixed_and_follow_ups_never_hold_the_approval(
        self, review_project: Path
    ) -> None:
        """Proves the parity row of ``TKT-12``."""
        blocking = a_finding("Fix the name.")
        follow_up = a_finding("Rename later.", blocking=False)
        review, _, fixer = a_review(review_project, [changes(blocking, follow_up), approval(follow_up)])
        record = asyncio.run(review.review())
        assert fixer.calls == [[blocking]]
        assert record.blocking == []
        assert record.follow_ups == [follow_up]
        assert follow_up.text in " ".join(TicketProgressFile(ticket_folder(review_project)).follow_ups())
        assert (ticket_folder(review_project) / "REVIEW.md").is_file()

    def test_one_full_review_is_followed_by_confirm_reviews_only_until_the_run_stops(
        self, review_project: Path
    ) -> None:
        """Proves the parity row of ``TKT-12``."""
        blocking = a_finding("Fix the name.")
        answers = [changes(blocking) for _ in range(TicketReview.FIX_ROUNDS_MAX + 1)]
        review, agent, fixer = a_review(review_project, answers)
        with pytest.raises(SETicketReviewBlocked):
            asyncio.run(review.review())
        assert [mode for mode, _ in agent.calls] == [ReviewMode.FULL] + [ReviewMode.CONFIRM] * 2
        assert len(fixer.calls) == TicketReview.FIX_ROUNDS_MAX
        assert not (ticket_folder(review_project) / "REVIEW.md").exists()

    def test_a_run_after_a_stop_only_confirms_the_findings_left_open(self, review_project: Path) -> None:
        """Proves the parity row of ``TKT-12``."""
        blocking = a_finding("Fix the name.")
        answers = [changes(blocking) for _ in range(TicketReview.FIX_ROUNDS_MAX + 1)]
        stopped, _, _ = a_review(review_project, answers)
        with pytest.raises(SETicketReviewBlocked):
            asyncio.run(stopped.review())
        review, agent, _ = a_review(review_project, [approval()])
        asyncio.run(review.review())
        assert agent.calls == [(ReviewMode.CONFIRM, [blocking])]

    @pytest.mark.parametrize("content", ["not json", "{}"])
    def test_an_unreadable_findings_file_means_no_open_finding(self, review_project: Path, content: str) -> None:
        """Proves the parity row of ``TKT-12``."""
        path = record_file(review_project).path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        review, agent, _ = a_review(review_project, [approval()])
        asyncio.run(review.review())
        assert [mode for mode, _ in agent.calls] == [ReviewMode.FULL]

    @pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="The engine lacks a confirm review over the diff of the fixes."
    )
    def test_a_confirm_review_reads_only_what_the_fixes_changed(
        self, tmp_path: Path, run_project: Path, run_tasks: List[PlanTask]
    ) -> None:
        """Proves the parity row of ``TKT-12``."""
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K01": [{"write": {"tests/test_new.py": "UNTOUCHED_BY_THE_FIX = 1\n"}}],
            "K02": [{"write": {"src/new.py": "NEW = 1\n"}}, {"write": {"src/new.py": "NEW = 2\n"}}],
            "review": [a_blocking_answer("src/new.py")],
        }
        adapter, run = a_ticket_run(run_project, tmp_path / "stand-in", run_tasks, steps)
        asyncio.run(run.execute())
        confirm = [request.prompt for request in adapter.requests if "Task: review" in request.prompt][-1]
        assert "NEW = 2" in confirm
        assert "UNTOUCHED_BY_THE_FIX" not in confirm

    @pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="The engine lacks the explanation documents of a ticket."
    )
    def test_a_complete_run_writes_how_the_ticket_works_and_why(
        self, tmp_path: Path, run_project: Path, run_tasks: List[PlanTask]
    ) -> None:
        """Proves the parity row of ``TKT-14``."""
        _, run = a_ticket_run(run_project, tmp_path / "stand-in", run_tasks)
        asyncio.run(run.execute())
        folder = run_project / "docs" / "tickets" / TICKET
        assert (folder / "EXPLAIN.md").is_file()
        assert (folder / "IMPLEMENTATION.md").is_file()

    @pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="The engine lacks the check of the documents before the commit."
    )
    def test_a_ticket_without_its_documents_is_not_committed(
        self, finish_project: Callable[[], Tuple[Path, HarnessConfig]]
    ) -> None:
        """Proves the parity row of ``TKT-14``."""
        root, config = finish_project()
        with contextlib.suppress(SEException):
            asyncio.run(a_finish(root, a_stand_in(root, config)).execute())
        assert git(root, "branch", "--list", BRANCH) == ""
