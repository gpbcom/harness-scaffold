from __future__ import annotations

# Standard library imports
from datetime import datetime
from pathlib import Path

# First-party imports
from tests.harness.worker_checks.helpers import (
    ROLE,
    checks_file,
    commit,
    git,
    listed,
    make_plain_folder,
    make_team_worktree,
    recorded,
    run_check,
)


class TestWorkerChecks:
    def test_a_passing_command_records_exit_code_zero(self, tmp_path: Path) -> None:
        worktree = make_team_worktree(tmp_path)
        result = run_check(worktree, "true")
        assert result.returncode == 0
        assert [entry["exit_code"] for entry in recorded(worktree)] == [0]

    def test_a_failing_command_records_its_code_and_the_script_exits_with_it(self, tmp_path: Path) -> None:
        worktree = make_team_worktree(tmp_path)
        result = run_check(worktree, "exit 3")
        assert result.returncode == 3
        assert [entry["exit_code"] for entry in recorded(worktree)] == [3]

    def test_the_command_is_recorded_verbatim(self, tmp_path: Path) -> None:
        worktree = make_team_worktree(tmp_path)
        command = "echo  'a  b' && true"
        run_check(worktree, command)
        assert recorded(worktree)[0]["command"] == command

    def test_the_output_of_the_command_passes_through_unchanged(self, tmp_path: Path) -> None:
        worktree = make_team_worktree(tmp_path)
        result = run_check(worktree, "echo hello-out; echo hello-err >&2")
        assert "hello-out" in result.stdout
        assert "hello-err" in result.stderr

    def test_the_command_runs_at_the_worktree_root(self, tmp_path: Path) -> None:
        worktree = make_team_worktree(tmp_path)
        (worktree / "sub").mkdir()
        result = run_check(worktree / "sub", "pwd")
        assert result.stdout.strip() == str(worktree.resolve())

    def test_the_commit_recorded_is_the_full_sha_of_head(self, tmp_path: Path) -> None:
        worktree = make_team_worktree(tmp_path)
        run_check(worktree, "true")
        assert recorded(worktree)[0]["commit"] == git(worktree, "rev-parse", "HEAD")

    def test_the_commit_recorded_moves_after_a_new_commit(self, tmp_path: Path) -> None:
        worktree = make_team_worktree(tmp_path)
        run_check(worktree, "true")
        new_head = commit(worktree, "second.txt")
        run_check(worktree, "true")
        commits = [entry["commit"] for entry in recorded(worktree)]
        assert commits[1] == new_head
        assert commits[0] != commits[1]

    def test_runs_are_appended_in_order(self, tmp_path: Path) -> None:
        worktree = make_team_worktree(tmp_path)
        for command in ("true", "exit 2", "echo third"):
            run_check(worktree, command)
        assert [entry["command"] for entry in recorded(worktree)] == ["true", "exit 2", "echo third"]

    def test_the_time_of_a_run_is_an_iso_8601_utc_date(self, tmp_path: Path) -> None:
        worktree = make_team_worktree(tmp_path)
        run_check(worktree, "true")
        at = str(recorded(worktree)[0]["at"])
        offset = datetime.fromisoformat(at.replace("Z", "+00:00")).utcoffset()
        assert offset is not None
        assert offset.total_seconds() == 0

    def test_the_runs_are_stored_in_the_common_git_directory_by_role_slug(self, tmp_path: Path) -> None:
        worktree = make_team_worktree(tmp_path)
        run_check(worktree, "true")
        path = checks_file(worktree)
        assert path.is_file()
        assert path.is_relative_to(tmp_path / "main" / ".git")

    def test_list_prints_the_role_and_the_recorded_checks(self, tmp_path: Path) -> None:
        worktree = make_team_worktree(tmp_path)
        run_check(worktree, "true")
        run_check(worktree, "exit 4")
        role, checks = listed(worktree)
        assert role == ROLE
        assert [(entry["command"], entry["exit_code"]) for entry in checks] == [("true", 0), ("exit 4", 4)]

    def test_outside_a_team_worktree_the_script_exits_1_and_records_nothing(self, tmp_path: Path) -> None:
        folder = make_plain_folder(tmp_path)
        result = run_check(folder, "true")
        assert result.returncode == 1
        assert result.stderr.strip() != ""
        assert not (folder / ".git" / "erp").exists()

    def test_a_run_for_another_ticket_than_the_marker_is_refused(self, tmp_path: Path) -> None:
        worktree = make_team_worktree(tmp_path)
        result = run_check(worktree, "touch ran.txt", ticket="T9.02")
        assert result.returncode == 1
        assert "T9.02" in result.stderr
        assert not (worktree / "ran.txt").exists()
        assert recorded(worktree) == []
        assert not checks_file(worktree, "T9.02").exists()
