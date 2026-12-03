from __future__ import annotations

from pathlib import Path
from typing import Tuple

from bootstrap_harness.github.branches.sync.sync_lock import SyncLock
from tests.harness.tickets.helpers import SHARED_BRANCH, add_remote, branch_with_commit, git, make_repo
from tests.harness.tickets.sync.helpers import head_of, holds, snapshot, tickets

ORIGIN_DEVELOP = "origin/develop"
NOWHERE = "feature/nowhere"
CLEAN = "feature/clean"
DIRTY = "feature/dirty"
HERE = "feature/here"
CONFLICT = "feature/conflict"
MERGED = "feature/merged"


def advance_develop(main: Path) -> None:
    """A pull request merged on GitHub: ``origin/develop`` moves on, ``shared.txt`` changed."""
    git(main, "checkout", "-q", "develop")
    (main / "shared.txt").write_text("develop's version\n", encoding="utf-8")
    git(main, "add", "shared.txt")
    git(main, "commit", "-q", "-m", "merged on GitHub")
    git(main, "push", "-q", "origin", "develop")


def a_repository(tmp_path: Path) -> Tuple[Path, Path, Path]:
    """Live branches checked out nowhere, in a clean worktree, in a dirty one, in the main checkout, one that
    conflicts with develop, a merged one, ``feature/tickets`` and ``master``, then develop moves on GitHub."""
    main = make_repo(tmp_path)
    (main / "shared.txt").write_text("base\n", encoding="utf-8")
    git(main, "add", "shared.txt")
    git(main, "commit", "-q", "-m", "base")
    for branch in (NOWHERE, CLEAN, DIRTY, HERE, SHARED_BRANCH):
        branch_with_commit(main, branch, f"{branch.replace('/', '-')}.txt", "own work\n", f"own work of {branch}")
    branch_with_commit(main, CONFLICT, "shared.txt", "the branch's version\n", "conflicting work")
    branch_with_commit(main, MERGED, "merged.txt", "merged\n", "merged work")
    git(main, "merge", "-q", "--no-ff", MERGED, "-m", "merge")
    add_remote(main)
    advance_develop(main)
    clean = main.parent / "trees" / "clean"
    dirty = main.parent / "trees" / "dirty"
    git(main, "worktree", "add", "-q", str(clean), CLEAN)
    git(main, "worktree", "add", "-q", str(dirty), DIRTY)
    (dirty / "draft.txt").write_text("not committed\n", encoding="utf-8")
    git(main, "checkout", "-q", HERE)
    return main, clean, dirty


class TestSync:
    def test_sync_prunes_rebases_and_leaves_each_branch_with_its_reason(self, tmp_path: Path) -> None:
        main, clean, _ = a_repository(tmp_path)
        before = {branch: head_of(main, branch) for branch in ("develop", "master", SHARED_BRANCH, DIRTY, HERE)}
        conflict_before = head_of(main, CONFLICT)
        result = tickets(main, main, "sync")
        assert result.returncode == 0, result.stderr
        out = result.stdout
        assert f"{NOWHERE} rebased onto {ORIGIN_DEVELOP}" in out
        assert f"{CLEAN} rebased onto {ORIGIN_DEVELOP} in {clean}" in out
        assert f"{DIRTY} left" in out
        assert "uncommitted changes" in out
        assert f"{HERE} left: checked out in the main checkout" in out
        assert f"{CONFLICT} left" in out
        assert "conflicts, rebase it by hand" in out
        assert f"{MERGED} deleted" in out
        assert holds(main, NOWHERE, ORIGIN_DEVELOP)
        assert holds(main, CLEAN, ORIGIN_DEVELOP)
        assert git(clean, "rev-parse", "HEAD") == head_of(main, CLEAN)
        assert head_of(main, CONFLICT) == conflict_before
        assert {branch: head_of(main, branch) for branch in before} == before
        assert MERGED not in git(main, "branch", "--list", MERGED)
        assert not (main.parent / f".{main.name}-erp-sync").exists()
        assert "erp-sync-" not in git(main, "worktree", "list")

    def test_sync_never_pushes(self, tmp_path: Path) -> None:
        main, _, _ = a_repository(tmp_path)
        remote = main.parent / "origin.git"
        before = git(remote, "for-each-ref", "--format=%(refname) %(objectname)")
        assert tickets(main, main, "sync").returncode == 0
        assert git(remote, "for-each-ref", "--format=%(refname) %(objectname)") == before

    def test_a_second_sync_does_nothing(self, tmp_path: Path) -> None:
        main, _, _ = a_repository(tmp_path)
        assert tickets(main, main, "sync").returncode == 0
        before = snapshot(main)
        again = tickets(main, main, "sync")
        assert again.returncode == 0, again.stderr
        assert snapshot(main) == before
        assert "rebased" not in again.stdout
        assert "deleted" not in again.stdout

    def test_the_dry_run_changes_nothing(self, tmp_path: Path) -> None:
        main, _, _ = a_repository(tmp_path)
        before = snapshot(main)
        result = tickets(main, main, "sync", "--dry-run")
        assert result.returncode == 0, result.stderr
        assert f"would rebase {NOWHERE}" in result.stdout
        assert f"would delete {MERGED}" in result.stdout
        assert snapshot(main) == before
        assert not (main / ".git" / "erp" / "backups").exists()

    def test_sync_is_refused_in_a_linked_worktree(self, tmp_path: Path) -> None:
        main, clean, _ = a_repository(tmp_path)
        before = snapshot(main)
        result = tickets(clean, main, "sync")
        assert result.returncode == 1
        assert "main checkout" in result.stderr
        assert snapshot(main) == before

    def test_a_sync_that_finds_another_running_does_nothing(self, tmp_path: Path) -> None:
        main, _, _ = a_repository(tmp_path)
        before = snapshot(main)
        with SyncLock().held(main, "another sync"):
            result = tickets(main, main, "sync")
        assert result.returncode == 0, result.stderr
        assert "another tickets.py sync runs" in result.stderr
        assert snapshot(main) == before

    def test_without_a_remote_the_sync_uses_the_local_refs(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        branch_with_commit(main, NOWHERE, "own.txt", "own\n", "own work")
        git(main, "commit", "-q", "--allow-empty", "-m", "develop moves on")
        result = tickets(main, main, "sync")
        assert result.returncode == 0, result.stderr
        assert "no remote origin" in result.stderr
        assert holds(main, NOWHERE, "develop")

    def test_a_temporary_worktree_a_killed_sync_left_is_removed(self, tmp_path: Path) -> None:
        main, _, _ = a_repository(tmp_path)
        leftover = main.parent / f".{main.name}-erp-sync" / "erp-sync-99999"
        git(main, "worktree", "add", "-q", "--detach", str(leftover), "develop")
        assert tickets(main, main, "sync").returncode == 0
        assert not leftover.parent.exists()
        assert "erp-sync-" not in git(main, "worktree", "list")

    def test_a_rebase_that_conflicts_midway_is_aborted_and_its_temporary_worktree_removed(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        (main / "shared.txt").write_text("base\n", encoding="utf-8")
        git(main, "add", "shared.txt")
        git(main, "commit", "-q", "-m", "base")
        branch_with_commit(main, "feature/back-and-forth", "shared.txt", "changed\n", "change shared.txt")
        git(main, "checkout", "-q", "feature/back-and-forth")
        (main / "shared.txt").write_text("base\n", encoding="utf-8")
        git(main, "commit", "-q", "-am", "change it back")
        (main / "own.txt").write_text("own\n", encoding="utf-8")
        git(main, "add", "own.txt")
        git(main, "commit", "-q", "-m", "own work")
        before = head_of(main, "feature/back-and-forth")
        add_remote(main)
        advance_develop(main)
        result = tickets(main, main, "sync")
        assert result.returncode == 0, result.stderr
        assert "feature/back-and-forth left" in result.stdout
        assert "conflicts, rebase it by hand" in result.stdout
        assert "conflicts: aborted" in result.stderr
        assert head_of(main, "feature/back-and-forth") == before
        assert not (main.parent / f".{main.name}-erp-sync").exists()
        assert "erp-sync-" not in git(main, "worktree", "list")
