from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.harness.verification.runs.helpers import (
    TICKET,
    commit_file,
    evidence_exists,
    make_repo,
    open_record,
    run_checks,
    run_cli,
    stored_record,
    write_contract,
)


class TestVerificationRuns:
    def test_every_check_passing_gives_checked_with_its_evidence(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        contract = write_contract(tmp_path, starting)
        open_record(repo, contract, candidate)
        code, out = run_checks(repo, contract)
        assert code == 0
        assert out["state"] == "Checked"
        checks = out["checks"]
        assert isinstance(checks, list)
        assert [check["command"] for check in checks] == ["true", "true"]
        for check in checks:
            assert check["exit_code"] == 0
            assert check["status"] == "passed"
            assert evidence_exists(repo, check["evidence"])

    def test_a_checked_record_has_no_finding_and_no_verdict_yet(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        contract = write_contract(tmp_path, starting)
        open_record(repo, contract, candidate)
        run_checks(repo, contract)
        record = stored_record(repo)
        assert record["state"] == "Checked"
        assert record["findings"] == []
        assert record["verdict"] != "PASS"

    def test_a_failing_check_gives_changes_requested_with_its_finding(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        contract = write_contract(tmp_path, starting, [{"name": "lint", "command": "exit 1"}])
        open_record(repo, contract, candidate)
        code, out = run_checks(repo, contract)
        assert code == 0
        assert out["state"] == "Changes requested"
        findings = out["findings"]
        assert isinstance(findings, list)
        assert len(findings) == 1
        assert findings[0]["id"] == "F1"
        assert findings[0]["source"] == "check"
        assert "exit 1" in findings[0]["consequence"]

    def test_one_finding_is_made_for_each_failing_check(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        checks = [
            {"name": "lint", "command": "exit 1"},
            {"name": "types", "command": "true"},
            {"name": "tests", "command": "exit 3"},
        ]
        contract = write_contract(tmp_path, starting, checks)
        open_record(repo, contract, candidate)
        _, out = run_checks(repo, contract)
        findings = out["findings"]
        assert isinstance(findings, list)
        assert [finding["id"] for finding in findings] == ["F1", "F2"]

    def test_an_unknown_command_gives_blocked_and_never_passed(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        contract = write_contract(tmp_path, starting, [{"name": "lint", "command": "no-such-tool-xyz"}])
        open_record(repo, contract, candidate)
        _, out = run_checks(repo, contract)
        assert out["state"] == "Blocked"
        assert out["verdict"] != "PASS"
        assert stored_record(repo)["state"] == "Blocked"

    def test_a_blocked_check_wins_over_a_failed_one(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        checks = [{"name": "lint", "command": "exit 1"}, {"name": "types", "command": "no-such-tool-xyz"}]
        contract = write_contract(tmp_path, starting, checks)
        open_record(repo, contract, candidate)
        _, out = run_checks(repo, contract)
        assert out["state"] == "Blocked"

    def test_the_blocked_command_gives_blocked_with_its_reason(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        open_record(repo, write_contract(tmp_path, starting), candidate)
        code, out = run_cli(
            repo, "blocked", "--ticket", TICKET, "--check", "lint", "--reason", "The test stack is down."
        )
        assert code == 0
        assert out["state"] == "Blocked"
        assert "The test stack is down." in str(stored_record(repo))

    def test_a_blocked_record_reopened_on_the_same_commit_is_running_again(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        contract = write_contract(tmp_path, starting)
        open_record(repo, contract, candidate)
        run_cli(repo, "blocked", "--ticket", TICKET, "--check", "lint", "--reason", "The test stack is down.")
        code, out = open_record(repo, contract, candidate)
        assert code == 0
        assert out["state"] == "Running"
        assert out["number"] == 1
        assert stored_record(repo)["state"] == "Running"

    def test_run_on_a_checkout_at_another_commit_is_refused(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        contract = write_contract(tmp_path, starting)
        open_record(repo, contract, candidate)
        commit_file(repo, "other.txt", "other\n")
        code, out = run_checks(repo, contract)
        assert code == 1
        assert "refused" in out
        assert stored_record(repo)["state"] == "Running"

    @pytest.mark.parametrize("command", ["true", "exit 1"])
    def test_show_prints_the_latest_record(self, tmp_path: Path, command: str) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        contract = write_contract(tmp_path, starting, [{"name": "lint", "command": command}])
        open_record(repo, contract, candidate)
        run_checks(repo, contract)
        code, out = run_cli(repo, "show", "--ticket", TICKET)
        assert code == 0
        assert out["candidate_commit"] == candidate
        assert out["state"] == stored_record(repo)["state"]
