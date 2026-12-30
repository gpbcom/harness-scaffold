from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path
from typing import ClassVar, List

import pytest

from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.model.module.ticket.review.record.record import ReviewRecord
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.review.diff.diff import ReviewDiff
from hscaffold.module.ticket.review.exception import SETicketReviewBlocked
from hscaffold.module.ticket.review.review import TicketReview
from tests.module.ticket.review.review.helpers import (
    a_finding,
    a_repository,
    approval,
    changes,
    record_file,
    ticket_folder,
)
from tests.module.ticket.review.review.scope.stand_in_diff_agent import StandInDiffAgent
from tests.module.ticket.review.review.scope.stand_in_writing_fixer import StandInWritingFixer
from tests.module.ticket.run.helpers import TICKET


class TestReviewScope:
    OWN_FILES: ClassVar[List[str]] = ["src/app.py", "tests/test_app.py"]
    WRONG: ClassVar[str] = "value = 'wrong'\n"
    FIXED: ClassVar[str] = "value = 'fixed'\n"
    UNTOUCHED: ClassVar[str] = "def test_untouched_by_the_fix() -> None:\n    assert True\n"

    def _root(self, tmp_path: Path) -> Path:
        root = a_repository(tmp_path)
        (root / "src" / "app.py").write_text(self.WRONG, encoding="utf-8")
        (root / "tests" / "test_app.py").write_text(self.UNTOUCHED, encoding="utf-8")
        return root

    def _review(self, root: Path, agent: StandInDiffAgent, content: str) -> TicketReview:
        fixer = StandInWritingFixer(root, "src/app.py", content)
        return TicketReview(root, TICKET, list(self.OWN_FILES), fixer.fix, agent=agent)

    def _git(self, root: Path, *arguments: str) -> str:
        return subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True, text=True).stdout

    def test_the_confirm_review_after_a_fix_round_reads_only_the_fix(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        blocking = a_finding("Fix the value.")
        follow_up = a_finding("Rename it later.", blocking=False)
        agent = StandInDiffAgent(root, [changes(blocking, follow_up), approval()])
        record = asyncio.run(self._review(root, agent, self.FIXED).review())
        assert [(mode, findings) for mode, _, findings in agent.calls] == [
            (ReviewMode.FULL, []),
            (ReviewMode.CONFIRM, [blocking]),
        ]
        confirmed = agent.calls[1][1]
        assert "+value = 'fixed'" in confirmed
        assert "test_untouched_by_the_fix" not in confirmed
        assert record.rounds == 1
        assert record.follow_ups == [follow_up]
        assert follow_up.text in " ".join(TicketProgressFile(ticket_folder(root)).follow_ups())
        assert follow_up.text in (ticket_folder(root) / "REVIEW.md").read_text(encoding="utf-8")

    def test_the_record_holds_the_git_tree_the_last_review_saw(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        agent = StandInDiffAgent(root, [changes(a_finding("Fix the value.")), approval()])
        record = asyncio.run(self._review(root, agent, self.FIXED).review())
        assert record.tree is not None
        assert self._git(root, "cat-file", "-t", record.tree).strip() == "tree"
        assert self._git(root, "show", f"{record.tree}:src/app.py") == self.FIXED
        assert self._git(root, "show", f"{record.tree}:tests/test_app.py") == self.UNTOUCHED

    def test_a_re_run_after_a_stop_reads_only_what_changed_since_the_saved_tree(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        blocking = a_finding("Still wrong.")
        stopped = StandInDiffAgent(root, [changes(blocking) for _ in range(TicketReview.FIX_ROUNDS_MAX + 1)])
        with pytest.raises(SETicketReviewBlocked):
            asyncio.run(self._review(root, stopped, self.WRONG).review())
        (root / "src" / "app.py").write_text(self.WRONG + "second = 'change'\n", encoding="utf-8")
        again = StandInDiffAgent(root, [approval()])
        asyncio.run(self._review(root, again, self.FIXED).review())
        assert [(mode, findings) for mode, _, findings in again.calls] == [(ReviewMode.CONFIRM, [blocking])]
        confirmed = again.calls[0][1]
        assert "+second = 'change'" in confirmed
        assert "+value = 'wrong'" not in confirmed
        assert "test_untouched_by_the_fix" not in confirmed

    def test_a_saved_record_with_no_tree_gives_the_whole_diff(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        blocking = a_finding("Fix the value.")
        record_file(root).write(ReviewRecord(ticket=TICKET, mode=ReviewMode.FULL, blocking=[blocking]))
        whole = asyncio.run(ReviewDiff(root).text(self.OWN_FILES))
        agent = StandInDiffAgent(root, [approval()])
        asyncio.run(self._review(root, agent, self.FIXED).review())
        assert agent.calls == [(ReviewMode.CONFIRM, whole, [blocking])]
