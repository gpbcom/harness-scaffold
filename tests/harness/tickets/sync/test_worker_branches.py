from __future__ import annotations

import json
from pathlib import Path
from typing import List

import pytest

from bootstrap_harness.github.branches.models.worker_use import WorkerUse
from bootstrap_harness.tickets.start.live_workflows import LiveWorkflows
from tests.harness.tickets.helpers import NEXT, git, lines, make_repo, open_ticket
from tests.harness.tickets.sync.helpers import OTHER_RUN, RUN, tickets, worker, workflow_run

BACKUP_REFS = "refs/erp-backup/"


def local_branches(main: Path) -> List[str]:
    return git(main, "for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines()


def verdict(main: Path, branch: str) -> str:
    found = [line for line in lines(tickets(main, main, "branches")) if branch in line.split()]
    assert len(found) == 1, found
    return found[0]


class TestWorkerBranches:
    def test_a_finished_runs_worker_is_pruned_with_its_worktree_and_backup_while_a_ticket_is_open(
        self, tmp_path: Path
    ) -> None:
        main = make_repo(tmp_path)
        open_ticket(main, NEXT)
        workflow_run(main, RUN, running=False)
        tree = worker(main, RUN, 3)
        branch = f"worktree-{RUN}-3"
        assert "🧹" in verdict(main, branch)
        result = tickets(main, main, "prune")
        assert result.returncode == 0, result.stderr
        assert branch not in local_branches(main)
        assert not tree.exists()
        [bundle] = sorted((main / ".git" / "erp" / "backups").glob("*.bundle"))
        heads = git(main, "bundle", "list-heads", str(bundle))
        assert f"refs/heads/{branch}" in heads
        assert BACKUP_REFS in heads

    def test_a_worker_whose_run_has_no_journal_is_pruned(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        open_ticket(main, NEXT)
        tree = worker(main, RUN, 1)
        assert tickets(main, main, "prune").returncode == 0
        assert f"worktree-{RUN}-1" not in local_branches(main)
        assert not tree.exists()

    def test_a_live_runs_worker_is_kept(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        workflow_run(main, RUN, running=True)
        workflow_run(main, OTHER_RUN, running=False)
        kept = worker(main, RUN, 2)
        gone = worker(main, OTHER_RUN, 2)
        assert "🔄" in verdict(main, f"worktree-{RUN}-2")
        assert "still runs" in verdict(main, f"worktree-{RUN}-2")
        assert tickets(main, main, "prune").returncode == 0
        assert f"worktree-{RUN}-2" in local_branches(main)
        assert kept.exists()
        assert not gone.exists()

    def test_a_locked_worktree_is_kept(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        tree = worker(main, RUN, 4)
        git(main, "worktree", "lock", str(tree))
        assert "locked" in verdict(main, f"worktree-{RUN}-4")
        assert tickets(main, main, "prune").returncode == 0
        assert f"worktree-{RUN}-4" in local_branches(main)
        assert tree.exists()
        git(main, "worktree", "unlock", str(tree))

    def test_the_worktree_of_a_pending_hand_off_of_an_open_ticket_is_kept(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        open_ticket(main, NEXT)
        tree = worker(main, RUN, 5)
        pending = main / ".git" / "erp" / NEXT / "pending"
        pending.mkdir(parents=True)
        record = {"task": "K05", "worktree": str(tree), "branch": f"worktree-{RUN}-5"}
        (pending / "K05.json").write_text(json.dumps(record), encoding="utf-8")
        assert "hand-off" in verdict(main, f"worktree-{RUN}-5")
        assert tickets(main, main, "prune").returncode == 0
        assert tree.exists()

    def test_a_worker_whose_name_carries_no_run_keeps_the_rule_of_before(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        open_ticket(main, NEXT)
        git(main, "branch", "worktree-agent-1", "develop")
        assert "a ticket is open" in verdict(main, "worktree-agent-1")
        git(main, "branch", "-D", "worktree-agent-1")
        git(main, "branch", "worktree-agent-1", "develop")
        (main / ".git" / "erp" / NEXT / "state.json").unlink()
        assert "🧹" in verdict(main, "worktree-agent-1")

    def test_the_running_runs_are_those_whose_journal_still_moves(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = make_repo(tmp_path)
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "claude-config"))
        workflow_run(main, RUN, running=True)
        workflow_run(main, OTHER_RUN, running=False)
        assert LiveWorkflows().running_runs(main) == {RUN}

    def test_the_use_of_a_worker_names_its_reason(self, tmp_path: Path) -> None:
        tree = tmp_path / "tree"
        use = WorkerUse(frozenset({tree.resolve()}), frozenset({RUN}), frozenset(), frozenset({"worktree-x"}), True)
        assert use.reason(f"worktree-{OTHER_RUN}-1", tree) == "its worktree is locked: its agent runs"
        assert use.reason("worktree-x", None) == "its hand-off waits to be integrated"
        assert use.reason(f"worktree-{RUN}-7", None) == f"its workflow run {RUN} still runs"
        assert use.reason(f"worktree-{OTHER_RUN}-1", None) is None
        assert use.reason("worktree-agent-1", None) == "a ticket is open: its workers may be running"
