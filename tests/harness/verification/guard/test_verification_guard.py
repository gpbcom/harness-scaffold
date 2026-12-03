from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.verification.guard.helpers import (
    SOURCE_FILE,
    TEST_BODY,
    TEST_FILE,
    TICKET,
    open_verification,
    read_record,
    run_script,
)


class TestVerificationGuard:
    def refused_names(self, refused: JsonTypes.Value) -> str:
        return json.dumps(refused)

    def test_a_clean_checkout_passes(self, tmp_path: Path) -> None:
        repo, _, _ = open_verification(tmp_path, ["true"])
        code, payload = run_script(repo, "guard", "--ticket", TICKET)
        assert code == 0
        assert payload == {"clean": True}

    def test_an_edited_source_file_is_refused_and_recorded_with_its_path(self, tmp_path: Path) -> None:
        repo, _, _ = open_verification(tmp_path, ["true"])
        (repo / SOURCE_FILE).write_text("VALUE = 2\n", encoding="utf-8")
        code, payload = run_script(repo, "guard", "--ticket", TICKET)
        assert code == 1
        assert "refused" in payload
        edits = read_record(repo)["refused_edits"]
        assert isinstance(edits, list)
        assert len(edits) == 1
        assert SOURCE_FILE in self.refused_names(edits[0])

    @pytest.mark.parametrize("name", ["new_file.py", "src/untracked.py"])
    def test_an_untracked_file_is_refused(self, tmp_path: Path, name: str) -> None:
        repo, _, _ = open_verification(tmp_path, ["true"])
        (repo / name).write_text("X = 1\n", encoding="utf-8")
        code, payload = run_script(repo, "guard", "--ticket", TICKET)
        assert code == 1
        assert "refused" in payload
        assert name in self.refused_names(read_record(repo)["refused_edits"])

    def test_a_deleted_file_is_refused(self, tmp_path: Path) -> None:
        repo, _, _ = open_verification(tmp_path, ["true"])
        (repo / SOURCE_FILE).unlink()
        code, _ = run_script(repo, "guard", "--ticket", TICKET)
        assert code == 1
        assert SOURCE_FILE in self.refused_names(read_record(repo)["refused_edits"])

    def test_a_removed_assert_in_a_test_file_is_recorded_as_removed_assertion(self, tmp_path: Path) -> None:
        repo, _, _ = open_verification(tmp_path, ["true"])
        (repo / TEST_FILE).write_text(TEST_BODY.replace("    assert 2 == 2\n", "    pass\n"), encoding="utf-8")
        code, _ = run_script(repo, "guard", "--ticket", TICKET)
        assert code == 1
        recorded = self.refused_names(read_record(repo)["refused_edits"])
        assert TEST_FILE in recorded
        assert "removed_assertion" in recorded

    def test_an_added_skip_marker_is_recorded_as_skipped_test(self, tmp_path: Path) -> None:
        repo, _, _ = open_verification(tmp_path, ["true"])
        skipped = "import pytest\n\n\n@pytest.mark.skip\n" + TEST_BODY
        (repo / TEST_FILE).write_text(skipped, encoding="utf-8")
        code, _ = run_script(repo, "guard", "--ticket", TICKET)
        assert code == 1
        assert "skipped_test" in self.refused_names(read_record(repo)["refused_edits"])

    def test_a_changed_assertion_is_recorded_as_changed_assertion(self, tmp_path: Path) -> None:
        repo, _, _ = open_verification(tmp_path, ["true"])
        (repo / TEST_FILE).write_text(TEST_BODY.replace("assert 2 == 2", "assert 2 == 3 - 1"), encoding="utf-8")
        code, _ = run_script(repo, "guard", "--ticket", TICKET)
        assert code == 1
        assert "changed_assertion" in self.refused_names(read_record(repo)["refused_edits"])

    def test_after_a_refusal_the_record_is_running_with_no_checks(self, tmp_path: Path) -> None:
        repo, commit, contract = open_verification(tmp_path, ["true"])
        code, _ = run_script(repo, "run", "--ticket", TICKET, "--contract", str(contract))
        assert code == 0
        assert read_record(repo)["state"] == "Checked"
        (repo / SOURCE_FILE).write_text("VALUE = 3\n", encoding="utf-8")
        code, _ = run_script(repo, "guard", "--ticket", TICKET)
        assert code == 1
        record = read_record(repo)
        assert record["state"] == "Running"
        assert record["checks"] == []
        assert record["signals"] == []
        assert record["candidate_commit"] == commit

    def test_a_refusal_adds_an_event_of_the_test_engineer(self, tmp_path: Path) -> None:
        repo, _, _ = open_verification(tmp_path, ["true"])
        (repo / SOURCE_FILE).write_text("VALUE = 4\n", encoding="utf-8")
        run_script(repo, "guard", "--ticket", TICKET)
        events = read_record(repo)["events"]
        assert isinstance(events, list)
        roles: List[JsonTypes.Value] = [event["role"] for event in events if isinstance(event, dict)]
        assert "test engineer" in roles

    def test_a_check_command_that_writes_a_tracked_file_makes_run_refuse(self, tmp_path: Path) -> None:
        repo, _, contract = open_verification(tmp_path, [f"echo changed > {SOURCE_FILE}"])
        code, payload = run_script(repo, "run", "--ticket", TICKET, "--contract", str(contract))
        assert code == 1
        assert "refused" in payload
        record = read_record(repo)
        assert record["state"] == "Running"
        assert SOURCE_FILE in self.refused_names(record["refused_edits"])
