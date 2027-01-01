from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue
from typer.testing import CliRunner

# First-party imports
from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.engine.orchestrator.worktree.handoff.exception import SEHandoffCommittedError
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.review.diff.diff import ReviewDiff
from hscaffold.module.ticket.run.exception import SETicketRunTaskFailed
from tests.module.ticket.finish.finish.helpers import BRANCH, a_finish, a_project, a_stand_in, committed_files
from tests.module.ticket.run.helpers import TICKET, a_console, a_task, a_ticket_run, git, worktrees

ProjectMaker = Callable[[List[PlanTask]], Path]
FAILED: Dict[str, JsonValue] = {"answer": {"status": "failed", "problem": "It cannot be done."}}
OWNERSHIP: Dict[str, List[str]] = {"K01": ["src/k01.py"], "K02": ["src/k02.py"]}


class TestWorktreeParity:
    def _write(self, folder: Path, name: str, text: str) -> None:
        target = folder / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def _hand_off(self, root: Path, task: str, files: Dict[str, str]) -> None:
        worktree = asyncio.run(WorktreeFolder(root, TICKET).create(task))
        for name, text in files.items():
            self._write(worktree.path, name, text)
        asyncio.run(HandoffFile(root, TICKET).save(worktree, HandoffStatus.DONE))

    def test_a_worker_starts_from_the_uncommitted_work_and_hands_off_only_its_own_changes(
        self, sample_project: ProjectMaker
    ) -> None:
        """Proves the parity rows of ``TKT-5`` and ``.claude/scripts/tickets/ticket_tree.py``."""
        root = sample_project([a_task("K01")])
        self._write(root, "src/earlier.py", "# an earlier wave\n")
        head = git(root, "rev-parse", "HEAD")

        worktree = asyncio.run(WorktreeFolder(root, TICKET).create("K01"))
        seen = (worktree.path / "src" / "earlier.py").read_text(encoding="utf-8")
        self._write(worktree.path, "src/k01.py", "# K01\n")
        handoff = asyncio.run(HandoffFile(root, TICKET).save(worktree, HandoffStatus.DONE))

        assert worktree.path != root
        assert seen == "# an earlier wave\n"
        assert handoff.files == ["src/k01.py"]
        assert not (root / "src" / "k01.py").exists()
        assert git(root, "rev-parse", "HEAD") == head

    def test_the_hand_off_of_a_worker_that_committed_is_refused(self, sample_project: ProjectMaker) -> None:
        """Proves the parity row of ``TKT-5``."""
        root = sample_project([a_task("K01")])
        worktree = asyncio.run(WorktreeFolder(root, TICKET).create("K01"))
        self._write(worktree.path, "src/k01.py", "# K01\n")
        git(worktree.path, "add", "-A")
        git(worktree.path, "commit", "-q", "-m", "Work of K01")

        with pytest.raises(SEHandoffCommittedError):
            asyncio.run(HandoffFile(root, TICKET).save(worktree, HandoffStatus.DONE))

    def test_a_wave_is_integrated_uncommitted_and_unstaged(self, sample_project: ProjectMaker) -> None:
        """Proves the parity row of ``.claude/scripts/tickets/ticket_tree.py``."""
        root = sample_project([a_task("K01"), a_task("K02")])
        head = git(root, "rev-parse", "HEAD")
        before = (root / "src" / "app.py").read_text(encoding="utf-8")
        self._hand_off(root, "K01", {"src/k01.py": "# K01\n"})
        self._hand_off(root, "K02", {"src/k02.py": "# K02\n", "src/app.py": "# not mine\n"})
        ownership = {**OWNERSHIP, "K03": ["src/app.py"]}

        result = asyncio.run(HandoffFile(root, TICKET).integrate(["K01", "K02"], ownership))

        assert result.integrated == ["K01", "K02"]
        assert result.refused == []
        assert [(change.owner, change.file) for change in result.forwarded] == [("K03", "src/app.py")]
        assert (root / "src" / "k01.py").read_text(encoding="utf-8") == "# K01\n"
        assert (root / "src" / "k02.py").read_text(encoding="utf-8") == "# K02\n"
        assert (root / "src" / "app.py").read_text(encoding="utf-8") == before
        assert git(root, "diff", "--cached", "--name-only") == ""
        assert git(root, "rev-parse", "HEAD") == head

    def test_the_integration_stops_at_the_first_patch_that_does_not_apply(self, sample_project: ProjectMaker) -> None:
        """Proves the parity row of ``.claude/scripts/tickets/ticket_tree.py``."""
        root = sample_project([a_task("K01"), a_task("K02")])
        self._hand_off(root, "K01", {"src/k01.py": "# K01\n"})
        self._hand_off(root, "K02", {"src/k02.py": "# K02\n"})
        self._write(root, "src/k01.py", "# written meanwhile\n")

        result = asyncio.run(HandoffFile(root, TICKET).integrate(["K01", "K02"], OWNERSHIP))

        assert result.conflict_task == "K01"
        assert result.pending == ["K02"]
        assert result.integrated == []

    def test_a_finished_ticket_is_one_commit_holding_only_its_own_files(self, tmp_path: Path) -> None:
        """Proves the parity row of ``TKT-5``."""
        root, config = a_project(tmp_path)
        self._write(root, "foreign.txt", "of another ticket\n")

        asyncio.run(a_finish(root, a_stand_in(root, config)).execute())

        assert git(root, "rev-list", "--count", f"develop..{BRANCH}") == "1"
        committed = committed_files(root, BRANCH)
        assert {"src/new.py", "tests/test_new.py"} <= set(committed)
        assert "foreign.txt" not in committed
        assert "foreign.txt" in git(root, "status", "--porcelain")
        assert len(worktrees(root)) == 1

    def test_a_run_that_stops_keeps_only_the_work_not_integrated_until_it_is(
        self, sample_project: ProjectMaker, tmp_path: Path
    ) -> None:
        """Proves the parity row of ``TKT-27``."""
        tasks = [a_task("K01"), a_task("K02")]
        root = sample_project(tasks)
        folder = WorktreeFolder(root, TICKET)
        _, stopped = a_ticket_run(root, tmp_path / "first", tasks, {"K02": [FAILED, FAILED]})
        with pytest.raises(SETicketRunTaskFailed):
            asyncio.run(stopped.execute())
        kept = asyncio.run(folder.paths())
        _, resumed = a_ticket_run(root, tmp_path / "second", tasks)

        asyncio.run(resumed.execute())

        assert kept == [folder.worktree_path("K02").resolve()]
        assert len(worktrees(root)) == 1
        assert not folder.path.exists()

    def test_the_next_run_removes_what_a_killed_run_left(self, sample_project: ProjectMaker, tmp_path: Path) -> None:
        """Proves the parity row of ``TKT-27``."""
        tasks = [a_task("K01")]
        root = sample_project(tasks)
        folder = WorktreeFolder(root, TICKET)
        asyncio.run(folder.create("K01"))
        self._write(folder.worktree_path("K09"), "left.txt", "unregistered\n")
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks)

        asyncio.run(run.execute())

        assert len(worktrees(root)) == 1
        assert not folder.path.exists()

    def test_the_diff_of_a_ticket_holds_its_own_changes_and_no_other(self, sample_project: ProjectMaker) -> None:
        """Proves the parity row of ``.claude/scripts/tickets/ticket_tree.py``."""
        root = sample_project([a_task("K01", files=["src/app.py"]), a_task("K02")])
        self._write(root, "src/app.py", "# changed by the ticket\n")
        self._write(root, "src/k02.py", "# added by the ticket\n")
        self._write(root, "src/foreign.py", "# of another ticket\n")
        own = DoneCheck(root, a_console()).own_files(TICKET)

        text = asyncio.run(ReviewDiff(root).text(own))

        assert "+# changed by the ticket" in text
        assert "+# added by the ticket" in text
        assert "of another ticket" not in text

    def test_the_person_can_ask_for_the_changes_of_one_ticket(
        self, sample_project: ProjectMaker, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Proves the parity row of ``ticket-tree-diff``."""
        root = sample_project([a_task("K01")])
        self._write(root, "src/k01.py", "# added by the ticket\n")
        monkeypatch.chdir(root)

        result = CliRunner().invoke(HscaffoldCommand().application(), ["ticket", "diff", TICKET])

        assert result.exit_code == 0
        assert "added by the ticket" in result.output
