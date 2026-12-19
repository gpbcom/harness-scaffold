"""``BranchRebuild`` replays the shared branch's own commits onto ``origin/develop`` (UC-F5-08, TKT-5, TKT-16)."""

from __future__ import annotations

# Standard library imports
import logging
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.rebuild.branch_rebuild import BranchRebuild
from tests.harness.ticket_tree.branch_rebuild.helpers import (
    OTHER_WORK,
    OWN_AUTHOR,
    OWN_BODY,
    OWN_FILE,
    OWN_SUBJECT,
    commit_own,
    develop_moves,
    fetch,
    main_with_remote,
    rebuild_folders,
    snapshot,
    with_other_ticket,
)
from tests.harness.ticket_tree.finish_onto_develop.moving_develop_locks import MovingDevelopLocks
from tests.harness.ticket_tree.helpers import OTHER, SHARED_BRANCH, TICKET, environment, git, make_repo

UV_ROOT = (
    '[project]\nname = "root"\nversion = "0.1.0"\nrequires-python = ">=3.13"\ndependencies = []\n\n'
    '[tool.uv]\npackage = false\n\n[tool.uv.workspace]\nmembers = ["pkgs/*"]\n'
)


def uv_member(name: str) -> str:
    return f'[project]\nname = "{name}"\nversion = "0.1.0"\nrequires-python = ">=3.13"\ndependencies = []\n'


def uv_files(base: Path, members: List[str]) -> Dict[str, str]:
    """Write a uv workspace of ``members`` in the empty folder ``base``, lock it offline, and return its files."""
    files = {"pyproject.toml": UV_ROOT, **{f"pkgs/{name}/pyproject.toml": uv_member(name) for name in members}}
    for relative, text in files.items():
        (base / relative).parent.mkdir(parents=True, exist_ok=True)
        (base / relative).write_text(text, encoding="utf-8")
    env = {**environment(), "UV_OFFLINE": "1"}
    subprocess.run(["uv", "lock"], cwd=base, check=True, capture_output=True, env=env)
    return {**files, "uv.lock": (base / "uv.lock").read_text(encoding="utf-8")}


def behind_main(tmp_path: Path, files: Dict[str, str]) -> Path:
    """Return a main checkout with one commit of its own, ``T9.01: ...``, after develop moved with ``files``."""
    main = main_with_remote(tmp_path, {"shared.txt": "shared\n"})
    commit_own(main, {OWN_FILE: "own\n"})
    develop_moves(tmp_path, files)
    return main


class TestBranchRebuild:
    def test_a_main_checkout_without_a_remote_is_not_behind(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        git(main, "checkout", "-q", "-b", SHARED_BRANCH)
        assert BranchRebuild([]).behind(main) is False

    def test_a_branch_at_origin_develop_is_not_behind(self, tmp_path: Path) -> None:
        main = main_with_remote(tmp_path)
        assert BranchRebuild([]).behind(main) is False

    def test_a_branch_ahead_of_origin_develop_is_not_behind(self, tmp_path: Path) -> None:
        main = main_with_remote(tmp_path)
        commit_own(main, {OWN_FILE: "own\n"})
        assert BranchRebuild([]).behind(main) is False

    def test_a_branch_is_behind_after_develop_moved_in_another_clone(self, tmp_path: Path) -> None:
        main = behind_main(tmp_path, {"harness.txt": "fixed\n"})
        assert BranchRebuild([]).behind(main) is True

    def test_own_commits_lists_what_origin_develop_lacks_oldest_first(self, tmp_path: Path) -> None:
        main = main_with_remote(tmp_path)
        first = commit_own(main, {"first.txt": "1\n"}, "T9.01: first")
        second = commit_own(main, {"second.txt": "2\n"}, "T9.01: second")
        assert BranchRebuild([]).own_commits(main, "origin/develop") == [first, second]

    def test_own_commits_is_empty_when_head_is_an_ancestor_of_the_target(self, tmp_path: Path) -> None:
        main = main_with_remote(tmp_path)
        develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        target = fetch(main)
        assert BranchRebuild([]).own_commits(main, target) == []

    def test_rebuilding_a_branch_that_is_not_behind_changes_nothing(self, tmp_path: Path) -> None:
        main = main_with_remote(tmp_path)
        commit_own(main, {OWN_FILE: "own\n"})
        before = snapshot(main)
        result = BranchRebuild([]).rebuild(main)
        assert result["moved"] is False
        assert result["head"] == before[0]
        assert result["rebuilt"] == []
        assert result["dropped"] == []
        assert snapshot(main) == before

    def test_an_own_commit_is_replayed_on_origin_develop_with_its_message_and_author(self, tmp_path: Path) -> None:
        main = behind_main(tmp_path, {"harness.txt": "fixed\n"})
        with_other_ticket(main)
        old = git(main, "rev-parse", "HEAD")
        result = BranchRebuild([]).rebuild(main)
        new = git(main, "rev-parse", "HEAD")
        assert result["moved"] is True
        assert result["onto"] == git(main, "rev-parse", "origin/develop")
        assert git(main, "log", "--format=%s", "origin/develop..HEAD") == OWN_SUBJECT
        git(main, "merge-base", "--is-ancestor", "origin/develop", "HEAD")
        assert git(main, "log", "-1", "--format=%B").strip() == f"{OWN_SUBJECT}\n\n{OWN_BODY}"
        assert git(main, "log", "-1", "--format=%an <%ae>") == OWN_AUTHOR
        assert result["rebuilt"] == [{"old": old, "new": new, "subject": OWN_SUBJECT}]
        assert (main / "harness.txt").read_text(encoding="utf-8") == "fixed\n"

    def test_another_tickets_uncommitted_file_stays_uncommitted(self, tmp_path: Path) -> None:
        main = behind_main(tmp_path, {"harness.txt": "fixed\n"})
        with_other_ticket(main)
        BranchRebuild([]).rebuild(main)
        assert (main / OTHER_WORK).read_text(encoding="utf-8") == "the other ticket's work\n"
        assert (main / "docs" / "tickets" / OTHER / "TICKET.md").is_file()
        assert (main / "docs" / "tickets" / TICKET / "TICKET.md").is_file()
        status = git(main, "status", "--porcelain", "--untracked-files=all")
        assert f"?? {OTHER_WORK}" in status
        assert OTHER_WORK not in git(main, "ls-files")

    def test_the_temporary_worktree_is_removed(self, tmp_path: Path) -> None:
        main = behind_main(tmp_path, {"harness.txt": "fixed\n"})
        BranchRebuild([]).rebuild(main)
        assert rebuild_folders(main) == []
        assert git(main, "worktree", "list", "--porcelain").count("worktree ") == 1

    def test_a_replayed_commit_whose_change_develop_already_holds_is_dropped(self, tmp_path: Path) -> None:
        main = behind_main(tmp_path, {OWN_FILE: "own\n", "harness.txt": "fixed\n"})
        old = git(main, "rev-parse", "HEAD")
        result = BranchRebuild([]).rebuild(main)
        assert result["dropped"] == [old]
        assert result["rebuilt"] == []
        assert git(main, "log", "--format=%s", "origin/develop..HEAD") == ""
        assert git(main, "rev-parse", "HEAD") == git(main, "rev-parse", "origin/develop")

    def test_a_conflict_on_an_ordinary_file_is_refused_and_changes_nothing(self, tmp_path: Path) -> None:
        main = main_with_remote(tmp_path)
        commit_own(main, {"a.txt": "own\nb\nc\n"})
        develop_moves(tmp_path, {"a.txt": "dev\nb\nc\n"})
        with_other_ticket(main)
        before = snapshot(main)
        with pytest.raises(SETicketTreeError) as refusal:
            BranchRebuild([]).rebuild(main)
        assert "a.txt" in str(refusal.value)
        assert OWN_SUBJECT in str(refusal.value)
        assert str(refusal.value).endswith("Nothing was changed.")
        assert snapshot(main) == before
        assert rebuild_folders(main) == []
        assert git(main, "worktree", "list", "--porcelain").count("worktree ") == 1

    @pytest.mark.skipif(shutil.which("uv") is None, reason="uv is not installed")
    def test_a_conflict_on_a_lock_file_takes_develops_version_and_regenerates_it(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("UV_OFFLINE", "1")
        for name in ("scratch-base", "scratch-own", "scratch-develop"):
            (tmp_path / name).mkdir()
        base = uv_files(tmp_path / "scratch-base", ["a"])
        own = uv_files(tmp_path / "scratch-own", ["a", "b"])
        other = uv_files(tmp_path / "scratch-develop", ["a", "c"])
        main = main_with_remote(tmp_path, base)
        commit_own(main, {name: text for name, text in own.items() if name != "pyproject.toml"})
        develop_moves(tmp_path, {name: text for name, text in other.items() if name != "pyproject.toml"})
        BranchRebuild([]).rebuild(main)
        committed = git(main, "show", "HEAD:uv.lock")
        assert 'name = "b"' in committed
        assert 'name = "c"' in committed
        assert git(main, "log", "--format=%s", "origin/develop..HEAD") == OWN_SUBJECT

    def test_a_main_checkout_that_is_not_on_the_shared_branch_is_refused(self, tmp_path: Path) -> None:
        main = main_with_remote(tmp_path)
        git(main, "checkout", "-q", "develop")
        with pytest.raises(SETicketTreeError, match=SHARED_BRANCH):
            BranchRebuild([]).rebuild(main)

    def test_a_merge_commit_among_the_own_commits_is_refused_and_changes_nothing(self, tmp_path: Path) -> None:
        main = main_with_remote(tmp_path)
        git(main, "checkout", "-q", "-b", "side")
        commit_own(main, {"side.txt": "side\n"}, "T9.01: on a side branch")
        git(main, "checkout", "-q", SHARED_BRANCH)
        commit_own(main, {OWN_FILE: "own\n"})
        git(main, "merge", "-q", "--no-ff", "side", "-m", "T9.01: merge the side branch")
        merge = git(main, "rev-parse", "HEAD")
        develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        before = snapshot(main)
        with pytest.raises(SETicketTreeError) as refusal:
            BranchRebuild([]).rebuild(main)
        assert merge[:7] in str(refusal.value)
        assert snapshot(main) == before
        assert rebuild_folders(main) == []

    def test_a_rebuild_lands_on_the_develop_pushed_after_the_last_fetch(self, tmp_path: Path) -> None:
        main = main_with_remote(tmp_path, {"shared.txt": "shared\n"})
        commit_own(main, {OWN_FILE: "own\n"})
        stale = git(main, "rev-parse", "origin/develop")
        target = develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        assert git(main, "rev-parse", "origin/develop") == stale
        result = BranchRebuild([]).rebuild(main)
        assert result["onto"] == target
        assert git(main, "rev-parse", "HEAD^") == target

    def test_a_failed_fetch_rebuilds_onto_the_origin_develop_it_has(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        main = behind_main(tmp_path, {"harness.txt": "fixed\n"})
        known = fetch(main)
        git(main, "remote", "set-url", "origin", str(tmp_path / "unreachable.git"))
        develop_moves(tmp_path, {"later.txt": "unseen\n"})
        with caplog.at_level(logging.WARNING):
            result = BranchRebuild([]).rebuild(main)
        assert result["onto"] == known
        assert git(main, "rev-parse", "HEAD^") == known
        assert git(main, "log", "--format=%s", "origin/develop..HEAD") == OWN_SUBJECT
        assert any("Could not fetch" in record.getMessage() for record in caplog.records)

    def test_a_refresh_lands_on_the_develop_that_moved_during_its_rebuild(self, tmp_path: Path) -> None:
        main = behind_main(tmp_path, {"harness.txt": "fixed\n"})
        first = fetch(main)
        notes: List[str] = []
        moving = MovingDevelopLocks(notes, lambda: develop_moves(tmp_path, {"merged.txt": "merged meanwhile\n"}))
        result = BranchRebuild(notes, locks=moving).refresh(main)
        target = git(tmp_path / "remote.git", "rev-parse", "develop")
        assert moving.moved == [target]
        assert target != first
        assert result["onto"] == target
        assert result["develop_moved"] == first
        assert git(main, "rev-parse", "HEAD^") == target
        assert git(main, "log", "--format=%s", f"{target}..HEAD") == OWN_SUBJECT
        assert (main / "merged.txt").read_text(encoding="utf-8") == "merged meanwhile\n"
