"""The code reviewer's verdict belongs to one commit, and a PASS is refused on false-confidence signals."""

from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.verification.verdicts.helpers import (
    MOCKS_ONLY_SPEC,
    REAL_FLOW_SPEC,
    TICKET,
    a_checked_record,
    a_finding,
    a_repository,
    git,
    latest_record,
    verification,
    write_contract,
    write_findings,
)

APP = {"frontend/backoffice/src/App.vue": "<template><div /></template>\n"}


class TestVerificationVerdict:
    def test_a_pass_on_a_checked_record_gives_passed_with_the_full_identifier(self, tmp_path: Path) -> None:
        repo, candidate, _ = a_checked_record(tmp_path)

        code, payload = verification(repo, "verdict", "--ticket", TICKET, "--commit", candidate, "--verdict", "PASS")

        assert code == 0
        assert payload["candidate_commit"] == candidate
        assert len(str(payload["candidate_commit"])) == 40
        record = latest_record(repo)
        assert record["state"] == "Passed"
        assert record["verdict"] == "PASS"

    def test_a_pass_for_another_commit_is_refused_and_recorded(self, tmp_path: Path) -> None:
        repo, candidate, _ = a_checked_record(tmp_path)
        other = git(repo, "rev-parse", "HEAD~1")
        events_before = len(latest_record(repo)["events"])  # type: ignore[arg-type]

        code, payload = verification(repo, "verdict", "--ticket", TICKET, "--commit", other, "--verdict", "PASS")

        assert code == 1
        assert "refused" in payload
        record = latest_record(repo)
        assert record["state"] == "Checked"
        assert record["candidate_commit"] == candidate
        assert len(record["events"]) > events_before  # type: ignore[arg-type]

    def test_a_pass_with_a_short_identifier_is_refused(self, tmp_path: Path) -> None:
        repo, candidate, _ = a_checked_record(tmp_path)

        code, payload = verification(
            repo, "verdict", "--ticket", TICKET, "--commit", candidate[:7], "--verdict", "PASS"
        )

        assert code == 1
        assert "refused" in payload
        assert latest_record(repo)["state"] == "Checked"

    def test_a_pass_on_a_running_record_is_refused(self, tmp_path: Path) -> None:
        repo, candidate = a_repository(tmp_path)
        contract = write_contract(tmp_path, git(repo, "rev-parse", "HEAD~1"), {"unit": "true"})
        verification(repo, "open", "--ticket", TICKET, "--commit", candidate, "--contract", str(contract))

        code, payload = verification(repo, "verdict", "--ticket", TICKET, "--commit", candidate, "--verdict", "PASS")

        assert code == 1
        assert "refused" in payload
        assert latest_record(repo)["state"] == "Running"

    def test_changes_requested_without_findings_is_refused(self, tmp_path: Path) -> None:
        repo, candidate, _ = a_checked_record(tmp_path)

        code, payload = verification(
            repo, "verdict", "--ticket", TICKET, "--commit", candidate, "--verdict", "CHANGES_REQUESTED"
        )

        assert code == 1
        assert "refused" in payload
        assert latest_record(repo)["state"] == "Checked"

    @pytest.mark.parametrize(
        "broken",
        [
            {"file": "", "line": 1, "consequence": "A consequence.", "correction": "A correction."},
            {"file": "work.txt", "line": 0, "consequence": "A consequence.", "correction": "A correction."},
            {"file": "work.txt", "line": 1, "consequence": "", "correction": "A correction."},
            {"file": "work.txt", "line": 1, "consequence": "A consequence.", "correction": ""},
            {"file": "work.txt", "line": 1, "consequence": "A consequence."},
        ],
    )
    def test_changes_requested_with_an_incomplete_finding_is_refused(
        self, tmp_path: Path, broken: JsonTypes.Object
    ) -> None:
        repo, candidate, _ = a_checked_record(tmp_path)
        findings = write_findings(tmp_path, [broken])

        code, payload = verification(
            repo,
            "verdict",
            "--ticket",
            TICKET,
            "--commit",
            candidate,
            "--verdict",
            "CHANGES_REQUESTED",
            "--findings",
            str(findings),
        )

        assert code == 1
        assert "refused" in payload
        assert latest_record(repo)["state"] == "Checked"

    def test_changes_requested_with_findings_gives_changes_requested(self, tmp_path: Path) -> None:
        repo, candidate, _ = a_checked_record(tmp_path)
        findings = write_findings(tmp_path, [a_finding()])

        code, _ = verification(
            repo,
            "verdict",
            "--ticket",
            TICKET,
            "--commit",
            candidate,
            "--verdict",
            "CHANGES_REQUESTED",
            "--findings",
            str(findings),
        )

        assert code == 0
        record = latest_record(repo)
        assert record["state"] == "Changes requested"
        assert record["verdict"] == "CHANGES_REQUESTED"
        recorded: List[JsonTypes.Object] = record["findings"]  # type: ignore[assignment]
        assert [finding["source"] for finding in recorded] == ["review"]
        assert recorded[0]["file"] == "work.txt"
        assert recorded[0]["line"] == 1

    def test_a_pass_on_a_front_end_tested_only_with_mocks_is_refused_with_a_signal(self, tmp_path: Path) -> None:
        files = {**APP, "frontend/backoffice/e2e/app.spec.ts": MOCKS_ONLY_SPEC}
        repo, candidate, _ = a_checked_record(tmp_path, files, {"playwright": "echo playwright"})

        code, payload = verification(repo, "verdict", "--ticket", TICKET, "--commit", candidate, "--verdict", "PASS")

        assert code == 1
        assert "refused" in payload
        record = latest_record(repo)
        assert record["state"] == "Changes requested"
        assert record["verdict"] == "CHANGES_REQUESTED"
        recorded: List[JsonTypes.Object] = record["findings"]  # type: ignore[assignment]
        signals = [finding for finding in recorded if finding["source"] == "signal"]
        assert signals
        assert any("full" in str(finding["correction"]).lower() for finding in signals)

    def test_a_pass_on_a_front_end_with_a_full_flow_test_is_given(self, tmp_path: Path) -> None:
        files = {**APP, "frontend/backoffice/e2e/app.spec.ts": REAL_FLOW_SPEC}
        repo, candidate, _ = a_checked_record(tmp_path, files, {"playwright": "echo playwright"})

        code, _ = verification(repo, "verdict", "--ticket", TICKET, "--commit", candidate, "--verdict", "PASS")

        assert code == 0
        assert latest_record(repo)["state"] == "Passed"
