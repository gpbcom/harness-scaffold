from __future__ import annotations

# Standard library imports
import io
import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.github.branches.branch_cleaner import BranchCleaner
from bootstrap_harness.github.branches.branch_printer import BranchPrinter
from bootstrap_harness.github.branches.models.branch_kind import BranchKind
from bootstrap_harness.github.branches.models.branch_verdict import BranchVerdict
from bootstrap_harness.tickets.cleanup.branch_verdicts import BranchVerdicts
from bootstrap_harness.tickets.cleanup.task_worktrees import TaskWorktrees
from bootstrap_harness.tickets.group.done_tickets import DoneTickets
from tests.harness.tickets.helpers import CHECK_PLAN_ENV, CLOSED_ENV, GRAPH_ENV, NEXT, git, make_repo, open_ticket

RUN = "wf_0a1b2c-3d4"


class TestCleanupBranchVerdicts:
    @pytest.fixture(autouse=True)
    def _environment(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv(GRAPH_ENV, str(tmp_path / "graph.json"))
        monkeypatch.setenv(CHECK_PLAN_ENV, "true")
        monkeypatch.setenv(CLOSED_ENV, "")
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "claude-config"))
        for name, value in {
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.com",
        }.items():
            monkeypatch.setenv(name, value)

    def _worker(self, main: Path, agent: int, ticket: str, moment: float) -> Tuple[Path, str]:
        """A finished worker worktree, with its ticket marker dated ``moment``."""
        branch = f"worktree-{RUN}-{agent}"
        tree = main.parent / "worktrees" / f"{RUN}-{agent}"
        git(main, "worktree", "add", "-q", "-b", branch, str(tree), "develop")
        marker = Path(git(tree, "rev-parse", "--absolute-git-dir")) / "erp-ticket"
        marker.write_text(f"{ticket}\n", encoding="utf-8")
        os.utime(marker, (moment, moment))
        return tree, branch

    def _record(self, main: Path, ticket: str, folder: str, task: str, tree: Path, branch: str) -> None:
        """A hand-off record naming a task and its worktree."""
        records = main / ".git" / "erp" / ticket / folder
        records.mkdir(parents=True, exist_ok=True)
        content = {"task": task, "worktree": str(tree), "branch": branch}
        (records / f"{task}-{tree.name}.json").write_text(json.dumps(content), encoding="utf-8")

    def _integrate(self, main: Path, ticket: str, task: str) -> None:
        state = main / ".git" / "erp" / ticket / "state.json"
        content = json.loads(state.read_text(encoding="utf-8"))
        content["integrated"] = [task]
        state.write_text(json.dumps(content), encoding="utf-8")

    def _setup(self, tmp_path: Path) -> Tuple[Path, Dict[str, Tuple[Path, str]]]:
        """An open ticket with an old and a new worktree of K01, and one of K02, an integrated task."""
        main = make_repo(tmp_path)
        open_ticket(main, NEXT)
        trees = {
            "old": self._worker(main, 1, NEXT, 1_000_000.0),
            "new": self._worker(main, 2, NEXT, 2_000_000.0),
            "integrated": self._worker(main, 3, NEXT, 3_000_000.0),
        }
        self._record(main, NEXT, "refused", "K01", *trees["old"])
        self._record(main, NEXT, "applied", "K01", *trees["new"])
        self._record(main, NEXT, "applied", "K02", *trees["integrated"])
        self._integrate(main, NEXT, "K02")
        return main, trees

    def _verdicts(self, main: Path, out: Optional[io.StringIO] = None) -> Tuple[BranchVerdicts, List[BranchVerdict]]:
        printer = BranchPrinter(stdout=out if out else io.StringIO(), stderr=io.StringIO())
        subject = BranchVerdicts(printer=printer, cleaner=BranchCleaner(printer=printer))
        _, verdicts = subject.verdicts(main, fetch=False)
        return subject, verdicts

    def _of(self, verdicts: List[BranchVerdict], branch: str) -> BranchVerdict:
        [found] = [verdict for verdict in verdicts if verdict.name == branch and not verdict.remote]
        return found

    def test_the_newest_worktree_of_a_task_not_integrated_is_kept_as_open(self, tmp_path: Path) -> None:
        main, trees = self._setup(tmp_path)
        _, verdicts = self._verdicts(main)
        kept = self._of(verdicts, trees["new"][1])
        assert kept.kind == BranchKind.OPEN
        assert kept.reason.startswith(TaskWorktrees.KEPT_PREFIX)
        assert not kept.deletable

    def test_the_older_worktree_of_that_task_and_that_of_an_integrated_task_stay_deletable(
        self, tmp_path: Path
    ) -> None:
        main, trees = self._setup(tmp_path)
        _, verdicts = self._verdicts(main)
        assert self._of(verdicts, trees["old"][1]).deletable
        assert self._of(verdicts, trees["integrated"][1]).deletable

    def test_clean_prints_one_line_per_kept_worktree_and_keeps_it_with_its_branch(self, tmp_path: Path) -> None:
        main, trees = self._setup(tmp_path)
        out = io.StringIO()
        subject, verdicts = self._verdicts(main, out)
        subject.clean(main, verdicts, dry_run=False)
        kept = self._of(verdicts, trees["new"][1])
        assert f"📌 {kept.worktree} kept: {kept.reason}" in out.getvalue().splitlines()
        assert out.getvalue().count("📌") == 1
        assert trees["new"][0].exists()
        assert trees["new"][1] in git(main, "branch", "--list", trees["new"][1])

    def test_clean_removes_the_other_worktrees_after_the_backup(self, tmp_path: Path) -> None:
        main, trees = self._setup(tmp_path)
        subject, verdicts = self._verdicts(main)
        subject.clean(main, verdicts, dry_run=False)
        for name in ("old", "integrated"):
            assert not trees[name][0].exists()
            assert git(main, "branch", "--list", trees[name][1]) == ""
        assert len(list((main / ".git" / "erp" / "backups").glob("*.bundle"))) == 1

    def test_a_dry_run_lists_the_kept_worktrees_and_removes_nothing(self, tmp_path: Path) -> None:
        main, trees = self._setup(tmp_path)
        out = io.StringIO()
        subject, verdicts = self._verdicts(main, out)
        subject.clean(main, verdicts, dry_run=True)
        assert out.getvalue().count("📌") == 1
        assert "would delete" in out.getvalue()
        assert all(tree.exists() for tree, _ in trees.values())
        assert not (main / ".git" / "erp" / "backups").exists()

    def test_a_worker_worktree_of_a_ticket_that_is_not_open_is_removed_as_before(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        tree, branch = self._worker(main, 1, NEXT, 1_000_000.0)
        self._record(main, NEXT, "refused", "K01", tree, branch)
        out = io.StringIO()
        subject, verdicts = self._verdicts(main, out)
        subject.clean(main, verdicts, dry_run=False)
        assert "📌" not in out.getvalue()
        assert not tree.exists()
        assert git(main, "branch", "--list", branch) == ""

    def test_the_verdicts_build_with_and_without_a_done_definition(self) -> None:
        assert isinstance(BranchVerdicts().keeper, TaskWorktrees)
        assert isinstance(BranchVerdicts(DoneTickets()).keeper, TaskWorktrees)
