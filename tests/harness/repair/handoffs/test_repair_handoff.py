from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# First-party imports
from tests.harness.repair.handoffs.helpers import (
    BACKEND,
    FINDING,
    FIXED_SOURCE,
    LOOSENED_TEST,
    SKIPPED_TEST,
    SOURCE_FILE,
    TEST_FILE,
    TESTER,
    WEAKENED_TEST,
    a_started_cycle,
    commit_files,
    hand_off,
    repairs_text,
    show_status,
)


class TestRepairHandoff:
    def test_a_handoff_that_removes_the_failing_assertion_is_refused_and_its_finding_stays_open(
        self, tmp_path: Path
    ) -> None:
        repo, candidate = a_started_cycle(tmp_path)
        commit_files(repo, {SOURCE_FILE: FIXED_SOURCE, TEST_FILE: WEAKENED_TEST}, "Repair by weakening")
        code, output = hand_off(repo, BACKEND, candidate)
        assert code == 1
        assert "refused" in output
        assert "removed_assertion" in json.dumps(output)
        assert "removed_assertion" in repairs_text(repo)
        assert "repaired" not in repairs_text(repo)

    def test_a_handoff_that_adds_a_skip_marker_is_refused(self, tmp_path: Path) -> None:
        repo, candidate = a_started_cycle(tmp_path)
        commit_files(repo, {SOURCE_FILE: FIXED_SOURCE, TEST_FILE: SKIPPED_TEST}, "Repair by skipping")
        code, output = hand_off(repo, BACKEND, candidate)
        assert code == 1
        assert "refused" in output
        assert "skipped_test" in json.dumps(output)

    def test_a_handoff_that_loosens_an_expected_value_is_refused(self, tmp_path: Path) -> None:
        repo, candidate = a_started_cycle(tmp_path)
        commit_files(repo, {TEST_FILE: LOOSENED_TEST}, "Repair by loosening")
        code, output = hand_off(repo, BACKEND, candidate)
        assert code == 1
        assert "refused" in output
        assert "changed_assertion" in json.dumps(output)

    def test_a_handoff_that_fixes_the_source_and_keeps_every_assertion_is_accepted_and_its_finding_repaired(
        self, tmp_path: Path
    ) -> None:
        repo, candidate = a_started_cycle(tmp_path)
        commit_files(repo, {SOURCE_FILE: FIXED_SOURCE}, "Fix the source")
        code, output = hand_off(repo, BACKEND, candidate)
        assert code == 0, output
        assert "refused" not in output
        assert "repaired" in repairs_text(repo)

    def test_a_refused_handoff_leaves_the_status_showing_the_finding_open(self, tmp_path: Path) -> None:
        repo, candidate = a_started_cycle(tmp_path)
        commit_files(repo, {SOURCE_FILE: FIXED_SOURCE, TEST_FILE: WEAKENED_TEST}, "Repair by weakening")
        hand_off(repo, BACKEND, candidate)
        code, output = show_status(repo)
        text = json.dumps(output)
        assert code == 0
        assert FINDING in text
        assert "open" in text
        assert "repaired" not in text

    def test_a_role_without_findings_is_refused(self, tmp_path: Path) -> None:
        repo, candidate = a_started_cycle(tmp_path)
        commit_files(repo, {SOURCE_FILE: FIXED_SOURCE}, "Fix the source")
        code, output = hand_off(repo, TESTER, candidate)
        assert code == 1
        assert "refused" in output
