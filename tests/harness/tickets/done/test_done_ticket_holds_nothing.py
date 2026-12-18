from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.tickets.start.ticket_ledger import TicketLedger
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates
from tests.harness.tickets.helpers import (
    CLOSED_ENV,
    DONE,
    ISSUES,
    NEXT,
    SAME_AREA,
    add_remote,
    git,
    legacy_ticket,
    lines,
    make_repo,
    open_ticket,
    run,
)


class TestDoneTicketHoldsNothing:
    def test_a_merged_ticket_left_in_its_own_worktree_is_no_open_ticket(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        legacy_ticket(main, DONE)
        shown = "\n".join(lines(run(main, "list")))
        assert DONE not in shown
        assert "No open ticket" in shown

    def test_a_ticket_whose_issue_is_closed_neither_shows_nor_locks_its_areas(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        legacy_ticket(main, NEXT)
        closed = str(ISSUES[NEXT])
        assert NEXT not in "\n".join(lines(run(main, "list", closed=closed)))
        result = run(main, "check", "--ticket", SAME_AREA, closed=closed)
        assert result.returncode == 0, result.stdout
        assert run(main, "check", "--ticket", SAME_AREA).returncode == 1

    def test_the_state_a_done_ticket_left_behind_holds_no_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(CLOSED_ENV, "")
        main = make_repo(tmp_path)
        open_ticket(main, DONE, ["src/a.py", f"docs/tickets/{DONE}/"])
        open_ticket(main, NEXT, ["src/b.py", f"docs/tickets/{NEXT}/"])
        owners = TicketStates().owners_of_files(main, SAME_AREA)
        assert owners.get("src/b.py") == NEXT
        assert "src/a.py" not in owners
        assert list(CheckRepository().open_ticket_files(main)) == [NEXT]
        assert list(TicketLedger().open_tickets(main)) == [NEXT]

    def test_a_ticket_merged_on_origin_develop_holds_nothing_in_a_shallow_clone(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(CLOSED_ENV, "")
        main = make_repo(tmp_path)
        add_remote(main)
        clone = tmp_path / "clone"
        git(
            tmp_path, "clone", "-q", "--depth", "1", "--branch", "develop", f"file://{tmp_path / 'origin.git'}", "clone"
        )
        (clone / ".claude").mkdir(exist_ok=True)
        github = (main / ".claude" / "github.json").read_text(encoding="utf-8")
        (clone / ".claude" / "github.json").write_text(github, encoding="utf-8")
        home = clone.parent / "clone-tickets" / DONE
        git(clone, "worktree", "add", "-b", f"feature/{DONE}", str(home), "develop")
        assert list(TicketLedger().open_tickets(clone)) == []
        assert TicketLedger().home_of(clone, DONE) == home
