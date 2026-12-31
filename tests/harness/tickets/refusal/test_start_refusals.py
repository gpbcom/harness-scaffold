from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from tests.harness.tickets.helpers import APPROVED, AWAITING, NEXT, OTHER_AREA, make_repo, run, write_plan

HELD = f"Start held: {NEXT} not done yet"


def events(main: Path, ticket: str) -> str:
    return (main / "docs" / "tickets" / ticket / "PROGRESS.md").read_text(encoding="utf-8")


class TestStartRefusals:
    def test_a_refusal_of_an_approved_ticket_is_one_event_however_often_it_is_checked(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        write_plan(main, OTHER_AREA, APPROVED)
        for _ in range(2):
            assert run(main, "check", "--ticket", OTHER_AREA).returncode == 1
        assert run(main, "next", OTHER_AREA).returncode == 0
        assert events(main, OTHER_AREA).count(HELD) == 1
        assert "| start rule | ⛔ |" in events(main, OTHER_AREA)

    def test_next_records_why_it_leaves_an_approved_ticket_out(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        write_plan(main, OTHER_AREA, APPROVED)
        assert run(main, "next", OTHER_AREA).stdout.strip() == ""
        assert events(main, OTHER_AREA).count(HELD) == 1

    def test_a_ticket_not_approved_records_nothing(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        write_plan(main, OTHER_AREA, AWAITING)
        assert run(main, "check", "--ticket", OTHER_AREA).returncode == 1
        assert "Start held" not in events(main, OTHER_AREA)

    def test_a_forced_start_records_nothing(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        write_plan(main, OTHER_AREA, APPROVED)
        assert run(main, "check", "--ticket", OTHER_AREA, "--force").returncode == 0
        assert "Start held" not in events(main, OTHER_AREA)
