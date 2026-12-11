"""``finish`` rebuilds the ticket on ``origin/develop``, with its own files and its generated files (UC-F5-08)."""

from __future__ import annotations

# Standard library imports
import shutil
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.harness.ticket_tree.finish_rebuild.helpers import (
    MINE,
    THEIRS,
    THEIRS_EXPLAIN,
    UV_LOCK,
    develop_adds_a_package,
    develop_moves,
    ticket_ready,
    two_tickets_ready,
    uv_workspace_ready,
)
from tests.harness.ticket_tree.helpers import (
    OTHER,
    SHARED_BRANCH,
    TICKET,
    TICKET_FOLDER,
    TICKET_TITLE,
    commit_count,
    documents_problems,
    git,
    run,
    run_json,
    state_path,
    worker_writes,
)


class TestTicketTreeFinishRebuild:
    def test_a_ticket_behind_develop_is_rebuilt_as_one_commit_on_it(self, tmp_path: Path) -> None:
        main = ticket_ready(tmp_path)
        target = develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        result = run_json(main, "finish", "--no-pull-request")
        assert "rebuilt" in result
        assert git(main, "rev-parse", f"{SHARED_BRANCH}^") == target
        assert git(main, "log", "--format=%s", f"{target}..{SHARED_BRANCH}").splitlines() == [TICKET_TITLE]
        assert git(tmp_path / "remote.git", "rev-parse", SHARED_BRANCH) == git(main, "rev-parse", SHARED_BRANCH)
        assert (main / "harness.txt").read_text(encoding="utf-8") == "fixed\n"

    def test_the_rebuilt_commit_holds_the_tickets_own_files_and_never_another_tickets(self, tmp_path: Path) -> None:
        main = two_tickets_ready(tmp_path)
        target = develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        result = run(main, "finish", "--no-pull-request")
        assert result.returncode == 0, result.stderr
        committed = git(main, "show", "--name-only", "--format=", SHARED_BRANCH).splitlines()
        assert git(main, "rev-parse", f"{SHARED_BRANCH}^") == target
        assert MINE in committed
        assert any(name.startswith(f"{TICKET_FOLDER}/") for name in committed)
        assert THEIRS not in committed
        assert not any(name.startswith(f"docs/tickets/{OTHER}/") for name in committed)
        status = git(main, "status", "--porcelain", "--untracked-files=all")
        assert THEIRS in status
        assert (main / THEIRS).read_text(encoding="utf-8") == "y = 2\n"

    @pytest.mark.skipif(shutil.which("uv") is None, reason="uv is not installed")
    def test_the_committed_uv_lock_is_rebuilt_on_the_new_base_with_the_tickets_own_files(self, tmp_path: Path) -> None:
        main = uv_workspace_ready(tmp_path)
        target = develop_adds_a_package(tmp_path)
        result = run(main, "finish", "--no-pull-request")
        assert result.returncode == 0, result.stderr
        assert git(main, "rev-parse", f"{SHARED_BRANCH}^") == target
        committed = git(main, "show", f"{SHARED_BRANCH}:{UV_LOCK}")
        assert 'name = "b"' in committed
        assert 'name = "d"' in committed
        assert "changed on develop" in git(main, "show", f"{SHARED_BRANCH}:pyproject.toml")

    def test_an_earlier_tickets_unmerged_commit_is_rebuilt_under_the_second_ticket(self, tmp_path: Path) -> None:
        main = two_tickets_ready(tmp_path)
        assert run(main, "finish", "--no-pull-request").returncode == 0
        target = develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        (main / "docs" / "tickets" / OTHER / "EXPLAIN.md").write_text(THEIRS_EXPLAIN, encoding="utf-8")
        assert run(main, "changes", "--write", ticket=OTHER).returncode == 0
        second = run(main, "finish", "--no-pull-request", ticket=OTHER)
        assert second.returncode == 0, second.stderr
        subjects = git(main, "log", "--format=%s", f"{target}..{SHARED_BRANCH}").splitlines()
        assert subjects == [f"{OTHER}: Second ticket", TICKET_TITLE]
        assert git(main, "rev-parse", f"{SHARED_BRANCH}~2") == target
        assert git(tmp_path / "remote.git", "rev-parse", SHARED_BRANCH) == git(main, "rev-parse", SHARED_BRANCH)

    def test_a_commit_whose_push_failed_is_rebuilt_and_pushed_without_a_second_commit(self, tmp_path: Path) -> None:
        main = ticket_ready(tmp_path)
        remote = tmp_path / "remote.git"
        away = tmp_path / "remote-away.git"
        remote.rename(away)
        assert run(main, "finish", "--no-pull-request").returncode != 0
        away.rename(remote)
        target = develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        again = run(main, "finish", "--no-pull-request")
        assert again.returncode == 0, again.stderr
        assert git(main, "log", "--format=%s", f"{target}..{SHARED_BRANCH}").splitlines() == [TICKET_TITLE]
        assert git(main, "rev-parse", f"{SHARED_BRANCH}^") == target
        assert git(remote, "rev-parse", SHARED_BRANCH) == git(main, "rev-parse", SHARED_BRANCH)

    def test_a_ticket_not_behind_develop_finishes_as_before(self, tmp_path: Path) -> None:
        main = ticket_ready(tmp_path)
        before = git(main, "rev-parse", "HEAD")
        result = run_json(main, "finish", "--no-pull-request")
        assert "rebuilt" not in result
        assert git(main, "rev-parse", f"{SHARED_BRANCH}^") == before

    def test_a_change_of_develop_that_does_not_merge_changes_nothing(self, tmp_path: Path) -> None:
        main = ticket_ready(tmp_path)
        worker_writes(main, "w2", "K02", {"a.txt": "a\nB\nc\n"})
        assert run(main, "integrate", "--task", "K02").returncode == 0
        assert documents_problems(main, "In [`a.txt:1`](../../../a.txt#L1).", "") == ""
        develop_moves(tmp_path, {"a.txt": "a\nX\nc\n"})
        head = git(main, "rev-parse", "HEAD")
        count = commit_count(main, SHARED_BRANCH)
        working_copy = (main / "a.txt").read_text(encoding="utf-8")
        result = run(main, "finish", "--no-pull-request")
        assert result.returncode == 1
        assert "a.txt" in result.stderr
        assert commit_count(main, SHARED_BRANCH) == count
        assert git(main, "rev-parse", "HEAD") == head
        assert (main / "a.txt").read_text(encoding="utf-8") == working_copy
        assert state_path(main, TICKET).exists()
