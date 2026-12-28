from __future__ import annotations

import asyncio
import shutil
from pathlib import Path
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.model.module.ticket.review.owner.owner import TaskFindings
from hscaffold.module.ticket.review.exception import (
    SETicketReviewBlocked,
    SETicketReviewError,
    SETicketReviewNoVerdict,
)
from hscaffold.module.ticket.review.fix.fix import ReviewFixRound
from tests.module.ticket.review.review.helpers import StandInFixer, a_finding, a_repository, a_review, changes
from tests.module.ticket.run.helpers import TICKET, a_task, git


def a_project_under_review(folder: Path) -> Path:
    if shutil.which("git") is None:
        pytest.skip("git is missing")
    root = a_repository(folder)
    (root / "src" / "app.py").write_text("print('changed')\n", encoding="utf-8")
    return root


def a_located_finding(file: Optional[str]) -> ReviewFinding:
    data: Dict[str, JsonValue] = {"severity": "blocking", "text": "The behaviour is wrong."}
    if file is not None:
        data["file"] = file
    return ReviewFinding.model_validate(data)


def a_fix_round(root: Path) -> ReviewFixRound:
    """Build a fix round used only to route findings, so it needs no agent, loader, integration or done check."""
    tasks = [a_task("K01", files=["src/app.py"]), a_task("K02", files=["src/other.py"])]
    return ReviewFixRound(root, TICKET, tasks, None, None, None)  # type: ignore[arg-type]


class TestRepairParity:
    def test_a_finding_goes_to_the_task_that_owns_its_file(self, tmp_path: Path) -> None:
        """Proves the parity row of ``.claude/scripts/repair/repair.py``."""
        first, second = a_located_finding("src/other.py"), a_located_finding("src/app.py")

        assert a_fix_round(tmp_path).owners([first, second]) == [
            TaskFindings(task_id="K01", findings=[second]),
            TaskFindings(task_id="K02", findings=[first]),
        ]

    @pytest.mark.xfail(strict=True, reason="The engine lacks a request for a new plan for a finding no task owns.")
    @pytest.mark.parametrize("file", ["src/unowned.py", None])
    def test_a_finding_no_task_owns_stops_the_repair(self, tmp_path: Path, file: Optional[str]) -> None:
        """Proves the parity row of ``.claude/scripts/repair/repair.py``."""
        with pytest.raises(SETicketReviewError):
            a_fix_round(tmp_path).owners([a_located_finding(file)])

    def test_the_third_rejection_after_two_repairs_goes_to_the_maintainer(self, tmp_path: Path) -> None:
        """Proves the parity row of ``.claude/scripts/repair/repair.py``."""
        answers = [changes(a_finding("Wrong.")) for _ in range(3)]
        review, _, fixer = a_review(a_project_under_review(tmp_path), answers)

        with pytest.raises(SETicketReviewBlocked):
            asyncio.run(review.review())

        assert len(fixer.calls) == 2

    def test_a_review_that_gives_no_verdict_uses_no_repair(self, tmp_path: Path) -> None:
        """Proves the parity row of ``.claude/scripts/repair/repair.py``."""
        blocked = SETicketReviewNoVerdict("The reviewer gave no verdict.", "Run it again.")
        review, _, fixer = a_review(a_project_under_review(tmp_path), [blocked])

        with pytest.raises(SETicketReviewNoVerdict):
            asyncio.run(review.review())

        assert fixer.calls == []

    @pytest.mark.xfail(strict=True, reason="The engine lacks a count of repair rounds kept from one run to the next.")
    def test_a_later_run_opens_no_further_repair(self, tmp_path: Path) -> None:
        """Proves the parity row of ``.claude/scripts/repair/repair.py``."""
        root = a_project_under_review(tmp_path)
        first, _, _ = a_review(root, [changes(a_finding("Wrong.")) for _ in range(3)])
        with pytest.raises(SETicketReviewBlocked):
            asyncio.run(first.review())
        fixer = StandInFixer()
        second, _, _ = a_review(root, [changes(a_finding("Wrong.")) for _ in range(3)], fixer)

        with pytest.raises(SETicketReviewBlocked):
            asyncio.run(second.review())

        assert fixer.calls == []

    @pytest.mark.parametrize(
        "text",
        [
            pytest.param(None, id="deleted"),
            pytest.param(
                "import pytest\n\n\n@pytest.mark.skip\ndef test_app() -> None:\n    assert True\n",
                id="skipped",
                marks=pytest.mark.xfail(strict=True, reason="The engine lacks a finding for a weakened test."),
            ),
        ],
    )
    def test_a_repair_that_weakens_a_test_is_not_integrated(self, tmp_path: Path, text: Optional[str]) -> None:
        """Proves the parity row of ``.claude/scripts/repair/repair.py``."""
        root = a_project_under_review(tmp_path)
        test_file = "tests/test_app.py"
        worktree = asyncio.run(WorktreeFolder(root, TICKET).create("K01"))
        if text is None:
            (worktree.path / test_file).unlink()
        else:
            (worktree.path / test_file).write_text(text, encoding="utf-8")
        handoffs = HandoffFile(root, TICKET)
        asyncio.run(handoffs.save(worktree, HandoffStatus.DONE))
        ownership: Dict[str, List[str]] = {"K01": [test_file]}

        asyncio.run(handoffs.integrate(["K01"], ownership, protected=[test_file]))

        assert git(root, "diff", "--name-only", "--", test_file) == ""
