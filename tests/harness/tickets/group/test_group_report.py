"""The checks of a pull request in the report count every conclusion, and only the latest run of each check name.

On 2026-12-21 the macOS job of #437 was cancelled, GitHub having no runner, and the report read ``✅8 ❌0 ⏳0 ⏭️1``:
``cancelled`` was counted nowhere, so the line looked green while ``automerge.yml`` could not merge it (L-143, TKT-9).
"""

from __future__ import annotations

# Standard library imports
import json
import subprocess
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.group.group_report import GroupReport


class TestGroupReport:
    def checks_of(self, runs: List[JsonTypes.Object]) -> str:
        payload = json.dumps({"total_count": len(runs), "check_runs": runs})
        counts = subprocess.run(
            ["jq", "-r", GroupReport.CHECKS_JQ], input=payload, capture_output=True, text=True, check=True
        ).stdout
        return GroupReport().checks_text("437", counts)

    def a_run(self, ident: int, name: str, conclusion: str = "success") -> JsonTypes.Object:
        status = "completed" if conclusion != "pending" else "queued"
        return {
            "id": ident,
            "name": name,
            "status": status,
            "conclusion": None if conclusion == "pending" else conclusion,
        }

    def test_a_cancelled_check_counts_as_failed(self) -> None:
        runs = [self.a_run(index, f"job {index}") for index in range(1, 9)]
        runs += [self.a_run(9, "skipped job", "skipped"), self.a_run(10, "macos", "cancelled")]
        assert self.checks_of(runs) == " · #437 ✅8 ❌1 ⏳0 ⏭️1"

    @pytest.mark.parametrize(
        ("conclusion", "expected"),
        [
            ("success", " · #437 ✅1 ❌0 ⏳0 ⏭️0"),
            ("failure", " · #437 ✅0 ❌1 ⏳0 ⏭️0"),
            ("cancelled", " · #437 ✅0 ❌1 ⏳0 ⏭️0"),
            ("timed_out", " · #437 ✅0 ❌1 ⏳0 ⏭️0"),
            ("action_required", " · #437 ✅0 ❌1 ⏳0 ⏭️0"),
            ("startup_failure", " · #437 ✅0 ❌1 ⏳0 ⏭️0"),
            ("stale", " · #437 ✅0 ❌1 ⏳0 ⏭️0"),
            ("neutral", " · #437 ✅0 ❌0 ⏳0 ⏭️1"),
            ("skipped", " · #437 ✅0 ❌0 ⏳0 ⏭️1"),
            ("pending", " · #437 ✅0 ❌0 ⏳1 ⏭️0"),
        ],
    )
    def test_every_conclusion_counts_in_one_state(self, conclusion: str, expected: str) -> None:
        assert self.checks_of([self.a_run(1, "test", conclusion)]) == expected

    def test_only_the_latest_run_of_a_rerun_check_counts(self) -> None:
        runs = [self.a_run(5, "macos", "pending"), self.a_run(2, "macos", "cancelled"), self.a_run(3, "linux")]
        assert self.checks_of(runs) == " · #437 ✅1 ❌0 ⏳1 ⏭️0"

    def test_a_failed_run_passed_on_rerun_counts_once_as_passed(self) -> None:
        runs = [self.a_run(2, "macos", "failure"), self.a_run(7, "macos"), self.a_run(3, "linux")]
        assert self.checks_of(runs) == " · #437 ✅2 ❌0 ⏳0 ⏭️0"

    def test_a_failed_run_being_rerun_counts_once_as_pending(self) -> None:
        runs = [self.a_run(7, "macos", "pending"), self.a_run(2, "macos", "failure"), self.a_run(3, "linux")]
        assert self.checks_of(runs) == " · #437 ✅1 ❌0 ⏳1 ⏭️0"

    def test_no_check_and_no_answer_count_nothing(self) -> None:
        assert self.checks_of([]) == " · #437 ✅0 ❌0 ⏳0 ⏭️0"
        assert GroupReport().checks_text("437", "") == " · #437 ✅0 ❌0 ⏳0 ⏭️0"
