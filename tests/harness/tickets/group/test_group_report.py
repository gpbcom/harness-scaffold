"""The checks of a pull request in the report count every conclusion, and only the latest run of each check name.

On 2026-12-21 the macOS job of #437 was cancelled, GitHub having no runner, and the report read ``✅8 ❌0 ⏳0 ⏭️1``:
``cancelled`` was counted nowhere, so the line looked green while ``automerge.yml`` could not merge it (L-143, TKT-9).
"""

from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.group.group_report import GroupReport


class TestGroupReport:
    def request(self, number: int, branch: str, title: str) -> JsonTypes.Object:
        return {"number": number, "headRefOid": f"sha{number}", "title": title, "headRefName": branch}

    def line_of(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, requests: List[JsonTypes.Object], ticket: str
    ) -> str:
        """Ask the report with a ``gh`` that lists ``requests`` and gives every commit one passing check."""
        main = tmp_path / "main"
        main.mkdir(exist_ok=True)
        subprocess.run(["git", "init", "-q", str(main)], check=True)
        subprocess.run(
            ["git", "-C", str(main), "remote", "add", "origin", "https://example.invalid/r.git"], check=False
        )
        tools = tmp_path / "tools"
        tools.mkdir(exist_ok=True)
        listing = tmp_path / "listing.json"
        listing.write_text(json.dumps(requests), encoding="utf-8")
        gh = tools / "gh"
        gh.write_text(
            f'#!/bin/sh\nif [ "$2" = "list" ]; then cat {listing}; else echo "success=1"; fi\n', encoding="utf-8"
        )
        gh.chmod(0o755)
        monkeypatch.setenv("PATH", f"{tools}:{os.environ['PATH']}")
        return GroupReport().pull_request_line(main, ticket)

    def test_a_ticket_in_its_own_home_is_not_shown_with_the_shared_branchs_other_ticket(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        requests = [self.request(443, "feature/tickets", "T7.03: Rules of the linter")]
        assert self.line_of(tmp_path, monkeypatch, requests, "T6.06") == ""

    def test_a_ticket_is_shown_with_the_pull_request_of_its_own_branch(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        requests = [
            self.request(443, "feature/tickets", "T7.03: Rules of the linter"),
            self.request(448, "feature/T6.06", "T6.06: Something"),
        ]
        assert self.line_of(tmp_path, monkeypatch, requests, "T6.06").startswith(" · #448 ")

    def test_a_ticket_is_shown_with_the_shared_branchs_pull_request_titled_with_its_id(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        requests = [self.request(443, "feature/tickets", "T7.03: Rules of the linter")]
        assert self.line_of(tmp_path, monkeypatch, requests, "T7.03").startswith(" · #443 ")
        assert self.line_of(tmp_path, monkeypatch, requests, "T7.0") == ""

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
