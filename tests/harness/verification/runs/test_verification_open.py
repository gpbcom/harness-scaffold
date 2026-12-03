from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.harness.verification.runs.helpers import git, make_repo, open_record, store_dir, write_contract


class TestVerificationOpen:
    def test_a_short_identifier_is_refused(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        code, out = open_record(repo, write_contract(tmp_path, starting), candidate[:7])
        assert code == 1
        assert "refused" in out

    def test_an_unknown_commit_is_refused(self, tmp_path: Path) -> None:
        repo, starting, _ = make_repo(tmp_path)
        code, out = open_record(repo, write_contract(tmp_path, starting), "a" * 40)
        assert code == 1
        assert "refused" in out

    def test_a_refused_opening_stores_no_record(self, tmp_path: Path) -> None:
        repo, starting, _ = make_repo(tmp_path)
        open_record(repo, write_contract(tmp_path, starting), "a" * 40)
        assert not (store_dir(repo) / "1.json").exists()

    @pytest.mark.parametrize("state", ["Draft", "Superseded", "Rejected"])
    def test_a_contract_not_approved_is_refused(self, tmp_path: Path, state: str) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        code, out = open_record(repo, write_contract(tmp_path, starting, state=state), candidate)
        assert code == 1
        assert "refused" in out

    @pytest.mark.parametrize("cycle", ["3", "-1", "9"])
    def test_a_cycle_outside_zero_to_two_is_refused(self, tmp_path: Path, cycle: str) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        code, out = open_record(repo, write_contract(tmp_path, starting), candidate, "--cycle", cycle)
        assert code == 1
        assert "refused" in out

    @pytest.mark.parametrize("cycle", [0, 1, 2])
    def test_a_cycle_from_zero_to_two_is_accepted(self, tmp_path: Path, cycle: int) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        code, out = open_record(repo, write_contract(tmp_path, starting), candidate, "--cycle", str(cycle))
        assert code == 0
        assert out["cycle"] == cycle

    def test_a_new_record_is_running_and_holds_the_full_identifier(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        code, out = open_record(repo, write_contract(tmp_path, starting), candidate)
        assert code == 0
        assert out["state"] == "Running"
        assert out["candidate_commit"] == candidate
        assert out["number"] == 1
        assert out["verdict"] is None

    def test_a_new_record_has_an_opened_event_by_the_release_engineer(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        _, out = open_record(repo, write_contract(tmp_path, starting), candidate)
        events = out["events"]
        assert isinstance(events, list)
        assert events[0]["event"] == "opened"
        assert events[0]["role"] == "release engineer"

    def test_the_record_is_stored_outside_the_tracked_files(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        open_record(repo, write_contract(tmp_path, starting), candidate)
        assert (store_dir(repo) / "1.json").is_file()
        assert git(repo, "status", "--porcelain", "--untracked-files=all") == ""

    def test_records_are_numbered_in_opening_order(self, tmp_path: Path) -> None:
        repo, starting, candidate = make_repo(tmp_path)
        contract = write_contract(tmp_path, starting)
        open_record(repo, contract, candidate)
        _, second = open_record(repo, contract, candidate)
        assert second["number"] == 2
