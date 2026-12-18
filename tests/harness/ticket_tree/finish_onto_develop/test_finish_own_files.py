"""``finish`` commits and pushes only the ticket's own files, in one commit, from a main checkout that also holds
another ticket's work and the person's own changes, uncommitted (TKT-5, TKT-16, L-123).

T5.22's second finish, run to repair its published branch, found no state, which its first finish had removed: its
own files then read as the whole checkout, and a second commit ``Tasks: none recorded.`` carried 74 files of other
tickets and of the person to GitHub.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Set

import pytest

from tests.harness.ticket_tree.finish_onto_develop.helpers import (
    GRAPH,
    MINE,
    THEIRS,
    develop_moves,
    remote_head,
    ticket_ready,
    tools,
)
from tests.harness.ticket_tree.helpers import (
    OTHER,
    SHARED_BRANCH,
    TICKET,
    TICKET_FOLDER,
    TICKET_TITLE,
    add_ticket,
    fake_gh,
    git,
    run,
    worker_writes,
)

OTHERS_CODE = "other/code.py"
PERSON_TRACKED = "a.txt"
PERSON_NEW = ".gitignore"


def others_at_work(main: Path) -> Dict[str, str]:
    """Leave another ticket's integrated work and the person's own changes uncommitted in the main checkout, and
    return each of their files with its content."""
    add_ticket(main, OTHER)
    assert run(main, "prepare", ticket=OTHER).returncode == 0
    worker_writes(main, "w2", "K01", {OTHERS_CODE: "OTHER = 1\n"}, ticket=OTHER)
    assert run(main, "integrate", "--task", "K01", ticket=OTHER).returncode == 0
    (main / PERSON_TRACKED).write_text("the person's own change\n", encoding="utf-8")
    (main / PERSON_NEW).write_text("scratch/\n", encoding="utf-8")
    names = [OTHERS_CODE, PERSON_TRACKED, PERSON_NEW, f"docs/tickets/{OTHER}/TICKET.md"]
    return {name: (main / name).read_text(encoding="utf-8") for name in names}


def pushed_files(main: Path) -> Set[str]:
    """Return every file the commits of the published shared branch change that ``develop`` lacks."""
    git(main, "fetch", "-q", "origin")
    listed = git(main, "log", "--format=", "--name-only", f"origin/develop..origin/{SHARED_BRANCH}")
    return {line for line in listed.splitlines() if line}


def assert_left_alone(main: Path, others: Dict[str, str]) -> None:
    """Assert that the other ticket's and the person's files are unchanged in the checkout, and still uncommitted."""
    for name, content in others.items():
        assert (main / name).read_text(encoding="utf-8") == content
        assert git(main, "status", "--porcelain", "--", name), name
        assert name not in pushed_files(main)


def assert_own_files_only(main: Path) -> None:
    """Assert that the published branch holds one commit of the ticket, which changes only its own files."""
    published = git(main, "log", "--format=%s", f"origin/develop..origin/{SHARED_BRANCH}").splitlines()
    assert published == [TICKET_TITLE]
    outside = {name for name in pushed_files(main) if name not in (MINE, GRAPH)}
    assert {name for name in outside if not name.startswith(f"{TICKET_FOLDER}/")} == set()


class TestFinishOwnFiles:
    def test_a_finish_in_a_busy_checkout_pushes_one_commit_of_the_tickets_own_files(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        tools(tmp_path, monkeypatch)
        main = ticket_ready(tmp_path, {MINE: "MINE = 1\n"})
        others = others_at_work(main)
        first = run(main, "finish", "--no-pull-request")
        assert first.returncode == 0, first.stderr
        assert_own_files_only(main)
        assert_left_alone(main, others)

    def test_a_finish_run_again_to_repair_its_published_branch_commits_nothing_more(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        tools(tmp_path, monkeypatch)
        main = ticket_ready(tmp_path, {MINE: "MINE = 1\n"})
        others = others_at_work(main)
        assert run(main, "finish", "--no-pull-request").returncode == 0
        develop_moves(tmp_path, "other", {THEIRS: "THEIRS = 1\n"})()
        explain = main / TICKET_FOLDER / "EXPLAIN.md"
        explain.write_text(explain.read_text(encoding="utf-8") + "\nEdited after the finish.\n", encoding="utf-8")
        again = run(main, "finish", env=fake_gh(tmp_path / "bin", open_pull_request=True, api_fails=False))
        assert again.returncode == 0, again.stderr
        assert remote_head(tmp_path) == git(main, "rev-parse", SHARED_BRANCH)
        assert git(main, "rev-parse", f"{SHARED_BRANCH}^") == remote_head(tmp_path, "develop")
        assert_own_files_only(main)
        assert_left_alone(main, others)
        assert git(main, "status", "--porcelain", "--", f"{TICKET_FOLDER}/EXPLAIN.md")

    def test_a_commit_of_the_ticket_that_holds_a_file_outside_its_own_is_never_pushed(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        tools(tmp_path, monkeypatch)
        main = ticket_ready(tmp_path, {MINE: "MINE = 1\n"})
        assert run(main, "finish", "--no-pull-request").returncode == 0
        published = remote_head(tmp_path)
        (main / "stray.txt").write_text("not the ticket's\n", encoding="utf-8")
        git(main, "add", "stray.txt")
        git(main, "commit", "-q", "-m", f"{TICKET}: a commit that holds another file")
        again = run(main, "finish", "--no-pull-request")
        assert again.returncode != 0
        assert "stray.txt" in again.stderr
        assert "Nothing was pushed" in again.stderr
        assert remote_head(tmp_path) == published
