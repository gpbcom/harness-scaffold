"""A worker starts from its own ticket's work, never from another running ticket's unfinished work (TKT-16, L-222).

Two tickets share the main checkout. T9.71 was converting a model's field to a model while T9.68's last worker ran:
the worker's copy of the checkout held T9.71's half-done change, so a test of T9.68 failed on a file of T9.71 that
T9.71's own plan fixed two waves later. The same test passed on a clean export of ``HEAD``, as CI runs it.
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# First-party imports
from tests.harness.ticket_tree.helpers import (
    OTHER,
    add_ticket,
    add_worktree,
    git,
    make_repo,
    run,
    run_json,
    worker_writes,
)


def two_tickets(tmp_path: Path) -> Path:
    """Prepare two tickets in one checkout: this one integrates ``src/mine.py``, the other one changes ``a.txt``."""
    main = make_repo(tmp_path)
    add_ticket(main, OTHER)
    run_json(main, "prepare")
    assert run(main, "prepare", ticket=OTHER).returncode == 0
    worker_writes(main, "w1", "K01", {"src/mine.py": "x = 1\n"})
    run_json(main, "integrate", "--task", "K01")
    worker_writes(main, "w2", "K01", {"src/theirs.py": "y = 2\n", "a.txt": "half done\n"}, ticket=OTHER)
    assert run(main, "integrate", "--task", "K01", ticket=OTHER).returncode == 0
    return main


class TestTicketTreeWorkerOwnWork:
    def test_a_worker_never_sees_another_ticket_s_unfinished_files(self, tmp_path: Path) -> None:
        main = two_tickets(tmp_path)
        worker = add_worktree(main, "w3")
        result = run(worker, "start")
        assert result.returncode == 0, result.stderr
        started = json.loads(result.stdout)
        assert (worker / "src" / "mine.py").read_text(encoding="utf-8") == "x = 1\n"
        assert not (worker / "src" / "theirs.py").exists()
        assert (worker / "a.txt").read_text(encoding="utf-8") == "a\nb\nc\n"
        assert not (worker / "docs" / "tickets" / OTHER).exists()
        assert "src/theirs.py" in started["left_out"]
        assert "a.txt" in started["left_out"]

    def test_the_other_ticket_s_worker_sees_only_its_own_files_too(self, tmp_path: Path) -> None:
        main = two_tickets(tmp_path)
        worker = add_worktree(main, "w3")
        assert run(worker, "start", ticket=OTHER).returncode == 0
        assert (worker / "src" / "theirs.py").read_text(encoding="utf-8") == "y = 2\n"
        assert (worker / "a.txt").read_text(encoding="utf-8") == "half done\n"
        assert not (worker / "src" / "mine.py").exists()

    def test_the_person_s_own_uncommitted_file_is_still_copied(self, tmp_path: Path) -> None:
        main = two_tickets(tmp_path)
        (main / "notes.txt").write_text("the person's own work\n", encoding="utf-8")
        worker = add_worktree(main, "w3")
        assert run(worker, "start").returncode == 0
        assert (worker / "notes.txt").read_text(encoding="utf-8") == "the person's own work\n"

    def test_a_hand_off_from_the_own_work_integrates_beside_the_other_ticket_s_files(self, tmp_path: Path) -> None:
        main = two_tickets(tmp_path)
        worker_writes(main, "w3", "K02", {"src/mine.py": "x = 2\n"})
        result = run(main, "integrate", "--task", "K02")
        assert result.returncode == 0, result.stderr
        assert (main / "src" / "mine.py").read_text(encoding="utf-8") == "x = 2\n"
        assert (main / "src" / "theirs.py").read_text(encoding="utf-8") == "y = 2\n"
        assert (main / "a.txt").read_text(encoding="utf-8") == "half done\n"
        assert git(main, "branch", "--show-current") == "feature/tickets"

    def test_a_ticket_alone_in_its_checkout_copies_all_the_work(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        run_json(main, "prepare")
        (main / "earlier.txt").write_text("integrated earlier\n", encoding="utf-8")
        worker = add_worktree(main, "w1")
        started = run_json(worker, "start")
        assert (worker / "earlier.txt").read_text(encoding="utf-8") == "integrated earlier\n"
        assert started["left_out"] == []
