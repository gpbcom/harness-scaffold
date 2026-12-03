from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from tests.harness.efficiency.helpers import FIRST, LATER, REPORT, git, make_repo, report_text, tickets


class TestEfficiencyGate:
    def test_a_ticket_of_the_next_phase_waits_for_the_report_of_a_done_phase(self, tmp_path: Path) -> None:
        result = tickets(make_repo(tmp_path), "check", "--ticket", LATER)
        assert result.returncode == 1
        assert "P8 is done" in result.stdout
        assert REPORT in result.stdout
        assert "efficiency.py collect --phase P8" in result.stdout

    def test_it_starts_once_the_report_is_valid_in_the_checkout(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        (main / REPORT).write_text(report_text(), encoding="utf-8")
        result = tickets(main, "check", "--ticket", LATER)
        assert (result.returncode, result.stdout) == (0, "")

    def test_a_report_out_of_shape_still_holds_it(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        (main / REPORT).write_text(report_text().replace("## 🔁 Rework\n", ""), encoding="utf-8")
        result = tickets(main, "check", "--ticket", LATER)
        assert result.returncode == 1
        assert "'## 🔁 Rework' is missing" in result.stdout

    def test_a_report_merged_on_develop_counts_before_the_shared_branch_follows_it(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        git(main, "checkout", "-q", "-b", "feature/tickets")
        git(main, "checkout", "-q", "develop")
        (main / REPORT).write_text(report_text(), encoding="utf-8")
        git(main, "add", REPORT)
        git(main, "commit", "-q", "-m", "Harness: the P8 report")
        git(main, "checkout", "-q", "feature/tickets")
        assert not (main / REPORT).exists()
        result = tickets(main, "check", "--ticket", LATER)
        assert (result.returncode, result.stdout) == (0, "")

    def test_force_starts_it_and_still_says_why(self, tmp_path: Path) -> None:
        result = tickets(make_repo(tmp_path), "check", "--ticket", LATER, "--force")
        assert result.returncode == 0
        assert REPORT in result.stdout

    def test_no_report_is_needed_while_the_phase_has_a_ticket_left(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path, merged=[FIRST])
        result = tickets(main, "check", "--ticket", LATER)
        assert REPORT not in result.stdout
