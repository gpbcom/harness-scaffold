from __future__ import annotations

# Standard library imports
import re
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.harness.check_runs.helpers import RESULT_KEYS, a_check, load_check_runs, run


class TestCheckRuns:
    def test_a_passing_check_records_its_command_exit_code_and_output(self, tmp_path: Path) -> None:
        command = "echo hello-evidence"
        [result] = run([a_check("Greeting", command)], tmp_path)
        assert result["command"] == command
        assert result["exit_code"] == 0
        assert result["status"] == "passed"
        assert result["reason"] == ""
        assert "hello-evidence" in Path(str(result["evidence"])).read_text(encoding="utf-8")

    def test_a_result_holds_every_field_of_the_contract(self, tmp_path: Path) -> None:
        [result] = run([a_check("Fields", "true")], tmp_path)
        assert sorted(result) == sorted(RESULT_KEYS)

    def test_the_evidence_holds_stdout_and_stderr_and_the_folder_is_created(self, tmp_path: Path) -> None:
        [result] = run([a_check("Both", "echo out-line; echo err-line >&2")], tmp_path)
        log = Path(str(result["evidence"]))
        assert log.parent == tmp_path / "evidence"
        text = log.read_text(encoding="utf-8")
        assert "out-line" in text
        assert "err-line" in text

    def test_the_check_runs_in_the_given_folder(self, tmp_path: Path) -> None:
        [result] = run([a_check("Where", "pwd")], tmp_path)
        assert str(tmp_path) in Path(str(result["evidence"])).read_text(encoding="utf-8")

    def test_a_failing_check_is_failed_with_its_exit_code(self, tmp_path: Path) -> None:
        [result] = run([a_check("Failing", "exit 3")], tmp_path)
        assert result["status"] == "failed"
        assert result["exit_code"] == 3

    @pytest.mark.parametrize("command", ["definitely-not-a-command-xyz", "exit 126", "exit 127"])
    def test_a_check_that_cannot_run_is_blocked_never_passed(self, tmp_path: Path, command: str) -> None:
        [result] = run([a_check("Missing", command)], tmp_path)
        assert result["status"] == "blocked"

    def test_a_check_slower_than_the_timeout_is_blocked_with_no_exit_code(self, tmp_path: Path) -> None:
        [result] = run([a_check("Slow", "sleep 5")], tmp_path, timeout_s=1)
        assert result["status"] == "blocked"
        assert result["exit_code"] is None
        assert str(result["reason"]) != ""

    def test_the_results_follow_the_order_of_the_checks(self, tmp_path: Path) -> None:
        names = ["Third", "First", "Second"]
        results = run([a_check(name, "true") for name in names], tmp_path)
        assert [result["name"] for result in results] == names

    def test_every_check_runs_even_after_one_fails(self, tmp_path: Path) -> None:
        results = run([a_check("Bad", "exit 1"), a_check("Good", "true")], tmp_path)
        assert [result["status"] for result in results] == ["failed", "passed"]

    def test_the_slug_of_a_name_holds_only_lowercase_letters_digits_and_dashes(self) -> None:
        slug = load_check_runs().slug("Unit tests (backend)")
        assert slug != ""
        assert re.fullmatch(r"[a-z0-9-]+", slug)
