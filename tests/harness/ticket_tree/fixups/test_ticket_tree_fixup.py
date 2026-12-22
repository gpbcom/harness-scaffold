"""``ticket_tree.py fixup`` fixes a finished ticket whose pull request goes red (L-70, TKT-15).

Before it, ``finish`` had removed the ticket's state, ``/ticket-run`` refused a ticket whose pull request was open, and
the guard refused a hand commit in the main checkout: T0.09's fix went through a branch made by hand (#179).
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Dict

from tests.harness.ticket_tree.helpers import (
    OTHER,
    SHARED_BRANCH,
    TICKET,
    add_ticket,
    documents_problems,
    fake_gh,
    gh_calls,
    git,
    make_repo,
    run,
    run_json,
    worker_writes,
)

SUBJECT = "Read the help without colours"
FIXED = "x = 2\n"
STRAY = "the person's own work\n"


def finished(tmp_path: Path) -> Path:
    """Finish the ticket with one file, its pull request open, and return the main checkout."""
    main = make_repo(tmp_path)
    remote = tmp_path / "remote.git"
    git(tmp_path, "init", "--bare", "-b", "develop", str(remote))
    git(main, "remote", "add", "origin", str(remote))
    git(main, "push", "origin", "develop")
    run_json(main, "prepare")
    worker_writes(main, "w1", "K01", {"src/new.py": "x = 1\n"})
    run_json(main, "integrate", "--task", "K01")
    assert documents_problems(main, "In [`src/new.py:1`](../../../src/new.py#L1).", "") == ""
    assert run(main, "finish", env=gh(tmp_path, True)).returncode == 0
    return main


def gh(tmp_path: Path, open_pull_request: bool) -> Dict[str, str]:
    return fake_gh(tmp_path / "bin", open_pull_request=open_pull_request, api_fails=False)


def fixup(main: Path, env: Dict[str, str], *paths: str, ticket: str = TICKET) -> subprocess.CompletedProcess[str]:
    arguments = [argument for path in paths for argument in ("--path", path)]
    return run(main, "fixup", "--subject", SUBJECT, *arguments, ticket=ticket, env=env)


class TestTicketTreeFixup:
    def test_a_fix_is_a_second_commit_of_the_ticket_pushed_to_its_open_pull_request(self, tmp_path: Path) -> None:
        main = finished(tmp_path)
        before = git(main, "rev-parse", "HEAD")
        (main / "src/new.py").write_text(FIXED, encoding="utf-8")
        (main / "stray.txt").write_text(STRAY, encoding="utf-8")
        result = fixup(main, gh(tmp_path, True), "src/new.py")
        assert result.returncode == 0, result.stderr
        assert git(main, "rev-parse", "HEAD~1") == before
        assert git(main, "log", "-1", "--format=%s") == f"{TICKET}: {SUBJECT}"
        assert git(main, "show", "--name-only", "--format=", "HEAD") == "src/new.py"
        assert git(tmp_path / "remote.git", "rev-parse", SHARED_BRANCH) == git(main, "rev-parse", "HEAD")
        assert (main / "stray.txt").read_text(encoding="utf-8") == STRAY
        assert git(main, "status", "--porcelain", "--", "src/new.py") == ""
        assert [call for call in gh_calls(tmp_path / "bin") if call[:3] == ["api", "-X", "PATCH"]]

    def test_a_branch_with_no_open_pull_request_is_refused_and_nothing_is_committed(self, tmp_path: Path) -> None:
        main = finished(tmp_path)
        before = git(main, "rev-parse", "HEAD")
        (main / "src/new.py").write_text(FIXED, encoding="utf-8")
        result = fixup(main, gh(tmp_path, False), "src/new.py")
        assert result.returncode == 1
        assert "No pull request" in result.stderr
        assert git(main, "rev-parse", "HEAD") == before

    def test_a_ticket_with_no_commit_waiting_is_refused(self, tmp_path: Path) -> None:
        main = finished(tmp_path)
        add_ticket(main, OTHER)
        (main / "src/new.py").write_text(FIXED, encoding="utf-8")
        result = fixup(main, gh(tmp_path, True), "src/new.py", ticket=OTHER)
        assert result.returncode == 1
        assert "has no commit" in result.stderr

    def test_paths_with_no_change_are_refused(self, tmp_path: Path) -> None:
        main = finished(tmp_path)
        before = git(main, "rev-parse", "HEAD")
        result = fixup(main, gh(tmp_path, True), "src/new.py")
        assert result.returncode == 1
        assert "nothing to commit" in result.stderr
        assert git(main, "rev-parse", "HEAD") == before

    def test_a_file_another_open_ticket_holds_is_refused(self, tmp_path: Path) -> None:
        main = finished(tmp_path)
        add_ticket(main, OTHER)
        assert run(main, "prepare", ticket=OTHER).returncode == 0
        worker_writes(main, "w2", "K01", {"src/theirs.py": "y = 2\n"}, ticket=OTHER)
        assert run(main, "integrate", "--task", "K01", ticket=OTHER).returncode == 0
        (main / "src/theirs.py").write_text("y = 3\n", encoding="utf-8")
        result = fixup(main, gh(tmp_path, True), "src/theirs.py")
        assert result.returncode == 1
        assert f"src/theirs.py ({OTHER})" in result.stderr

    def test_another_branch_than_the_shared_one_is_refused(self, tmp_path: Path) -> None:
        main = finished(tmp_path)
        git(main, "checkout", "-b", "feature/something-else")
        (main / "src/new.py").write_text(FIXED, encoding="utf-8")
        result = fixup(main, gh(tmp_path, True), "src/new.py")
        assert result.returncode == 1
        assert SHARED_BRANCH in result.stderr
        assert f"feature/{TICKET}" in result.stderr

    def test_a_fix_in_the_tickets_own_home_is_committed_and_pushed_on_its_own_branch(self, tmp_path: Path) -> None:
        main = finished(tmp_path)
        home = main.parent / f"{main.name}-tickets" / TICKET
        git(main, "worktree", "add", "-b", f"feature/{TICKET}", str(home), "HEAD")
        (home / "src/new.py").write_text(FIXED, encoding="utf-8")
        (home / "stray.txt").write_text(STRAY, encoding="utf-8")
        result = fixup(home, gh(tmp_path, True), "src/new.py")
        assert result.returncode == 0, result.stderr
        assert git(home, "log", "-1", "--format=%s") == f"{TICKET}: {SUBJECT}"
        assert git(home, "show", "--name-only", "--format=", "HEAD") == "src/new.py"
        assert git(tmp_path / "remote.git", "rev-parse", f"feature/{TICKET}") == git(home, "rev-parse", "HEAD")
        assert (home / "stray.txt").read_text(encoding="utf-8") == STRAY

    def test_a_fix_run_from_the_main_checkout_is_made_in_the_tickets_own_home(self, tmp_path: Path) -> None:
        main = finished(tmp_path)
        home = main.parent / f"{main.name}-tickets" / TICKET
        git(main, "worktree", "add", "-b", f"feature/{TICKET}", str(home), "HEAD")
        git(main, "reset", "-q", "--hard", "origin/develop")
        (home / "src/new.py").write_text(FIXED, encoding="utf-8")
        result = fixup(main, gh(tmp_path, True), "src/new.py")
        assert result.returncode == 0, result.stderr
        assert git(home, "log", "-1", "--format=%s") == f"{TICKET}: {SUBJECT}"
        assert git(tmp_path / "remote.git", "rev-parse", f"feature/{TICKET}") == git(home, "rev-parse", "HEAD")
        assert git(main, "rev-parse", "HEAD") == git(main, "rev-parse", "origin/develop")
