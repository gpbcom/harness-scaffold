"""``ticket_tree.py refresh`` replays the shared branch's own commits onto origin/develop (TKT-5, TKT-16)."""

from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from tests.harness.ticket_tree.helpers import SHARED_BRANCH, TICKET_FOLDER, git, run, run_json
from tests.harness.ticket_tree.refresh.helpers import (
    SHARED_BASE,
    SHARED_FILE,
    TICKET_COMMIT_SUBJECT,
    commit_ticket_work,
    develop_moves,
    snapshot,
    tickets_at_work,
)


class TestTicketTreeRefresh:
    def test_a_ticket_commit_is_replayed_onto_develop_and_the_uncommitted_work_stays(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path)
        commit_ticket_work(main, {"committed.txt": "finished ticket\n"})
        target = develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        result = run_json(main, "refresh")
        assert result["moved"] is True
        assert isinstance(result["rebuilt"], list)
        assert result["rebuilt"]
        git(main, "fetch", "-q", "origin")
        assert git(main, "log", "--format=%s", f"origin/develop..{SHARED_BRANCH}") == TICKET_COMMIT_SUBJECT
        git(main, "merge-base", "--is-ancestor", target, "HEAD")
        assert git(main, "branch", "--show-current") == SHARED_BRANCH
        assert (main / "committed.txt").read_text(encoding="utf-8") == "finished ticket\n"
        assert (main / "harness.txt").read_text(encoding="utf-8") == "fixed\n"
        assert (main / "a.txt").read_text(encoding="utf-8") == "A\nb\nc\n"
        assert (main / "mine.txt").is_file()
        assert (main / TICKET_FOLDER / "TICKET.md").is_file()
        assert git(main, "diff", "--name-only", "HEAD", "--", "a.txt") == "a.txt"
        assert "mine.txt" in git(main, "status", "--porcelain", "--untracked-files=all")
        assert run(main, "status").returncode == 0

    def test_the_replayed_commit_keeps_its_message(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path)
        commit_ticket_work(main, {"committed.txt": "finished ticket\n"})
        develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        assert run(main, "refresh").returncode == 0
        assert git(main, "log", "-1", "--format=%B").startswith(TICKET_COMMIT_SUBJECT)
        assert "Its body." in git(main, "log", "-1", "--format=%B")

    def test_without_a_commit_of_its_own_the_branch_moves_to_develop(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path)
        target = develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        result = run_json(main, "refresh")
        assert result["moved"] is True
        assert git(main, "rev-parse", "HEAD") == target
        assert (main / "harness.txt").read_text(encoding="utf-8") == "fixed\n"
        assert (main / "mine.txt").is_file()

    def test_up_to_date_it_changes_nothing_and_run_again_still_changes_nothing(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path)
        commit_ticket_work(main, {"committed.txt": "finished ticket\n"})
        before = snapshot(main)
        assert run_json(main, "refresh")["moved"] is False
        assert snapshot(main) == before
        assert run_json(main, "refresh")["moved"] is False
        assert snapshot(main) == before

    def test_a_committed_file_that_conflicts_with_develop_changes_nothing(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path)
        commit_ticket_work(main, {SHARED_FILE: "ONE\ntwo\nthree\n"})
        develop_moves(tmp_path, {SHARED_FILE: "uno\ntwo\nthree\n"})
        before = snapshot(main)
        result = run(main, "refresh")
        assert result.returncode == 1
        assert SHARED_FILE in result.stderr
        assert snapshot(main) == before
        assert (main / SHARED_FILE).read_text(encoding="utf-8") == "ONE\ntwo\nthree\n"
        assert (main / "a.txt").read_text(encoding="utf-8") == "A\nb\nc\n"

    def test_an_uncommitted_file_named_resolved_keeps_its_working_copy(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path)
        commit_ticket_work(main, {"committed.txt": "finished ticket\n"})
        develop_moves(tmp_path, {"a.txt": "X\nb\nc\n", "harness.txt": "fixed\n"})
        (main / "a.txt").write_text("X with the ticket's A\nb\nc\n", encoding="utf-8")
        result = run_json(main, "refresh", "--resolved", "a.txt")
        assert result["moved"] is True
        assert (main / "a.txt").read_text(encoding="utf-8") == "X with the ticket's A\nb\nc\n"
        assert (main / "harness.txt").read_text(encoding="utf-8") == "fixed\n"
        assert (main / "committed.txt").is_file()
        assert git(main, "log", "--format=%s", f"origin/develop..{SHARED_BRANCH}") == TICKET_COMMIT_SUBJECT

    def test_follow_develop_still_refuses_a_branch_with_commits_of_its_own(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path)
        commit_ticket_work(main, {"committed.txt": "finished ticket\n"})
        develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        before = snapshot(main)
        result = run(main, "follow-develop")
        assert result.returncode == 1
        assert "develop" in result.stderr
        assert snapshot(main) == before
        assert (main / SHARED_FILE).read_text(encoding="utf-8") == SHARED_BASE
