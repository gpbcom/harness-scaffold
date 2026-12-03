from __future__ import annotations

from pathlib import Path

from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.worker_handoff_evidence.helpers import (
    REQUIRED_CHECKS,
    a_handoff,
    a_refused_write,
    a_run,
    a_team,
    git,
    stored_handoff,
    submit_and_check,
    write_refused_writes,
    write_runs,
)


class TestWorkerHandoffChecks:
    def test_a_required_check_listed_without_an_exit_code_is_refused(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        handoff = a_handoff(team)
        handoff["checks"] = [{"command": REQUIRED_CHECKS[0]}, {"command": REQUIRED_CHECKS[1], "exit_code": 0}]
        result = submit_and_check(team, handoff)
        assert result["state"] == "Refused"
        assert result["exit_code"] == 1
        assert REQUIRED_CHECKS[0] in str(result["reason"])

    def test_a_required_check_missing_from_the_handoff_is_refused(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        handoff = a_handoff(team)
        handoff["checks"] = [{"command": REQUIRED_CHECKS[1], "exit_code": 0}]
        result = submit_and_check(team, handoff)
        assert result["state"] == "Refused"
        assert REQUIRED_CHECKS[0] in str(result["reason"])

    def test_an_exit_code_that_differs_from_the_latest_recorded_run_is_refused(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        write_runs(team, [a_run(REQUIRED_CHECKS[0], 1, team["tip"]), a_run(REQUIRED_CHECKS[1], 0, team["tip"])])
        result = submit_and_check(team, a_handoff(team))
        assert result["state"] == "Refused"
        assert REQUIRED_CHECKS[0] in str(result["reason"])

    def test_a_required_check_with_no_recorded_run_is_refused(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        write_runs(team, [a_run(REQUIRED_CHECKS[1], 0, team["tip"])])
        result = submit_and_check(team, a_handoff(team))
        assert result["state"] == "Refused"
        assert REQUIRED_CHECKS[0] in str(result["reason"])

    def test_a_recorded_run_on_an_older_commit_than_the_branch_tip_is_refused(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        older = git(Path(team["worktree"]), "rev-parse", "HEAD~1")
        write_runs(team, [a_run(REQUIRED_CHECKS[0], 0, older), a_run(REQUIRED_CHECKS[1], 0, team["tip"])])
        result = submit_and_check(team, a_handoff(team))
        assert result["state"] == "Refused"
        assert REQUIRED_CHECKS[0] in str(result["reason"])

    def test_a_failed_required_check_with_a_blocker_is_blocked_not_accepted(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        write_runs(team, [a_run(REQUIRED_CHECKS[0], 1, team["tip"]), a_run(REQUIRED_CHECKS[1], 0, team["tip"])])
        handoff = a_handoff(team)
        handoff["checks"] = [
            {"command": REQUIRED_CHECKS[0], "exit_code": 1},
            {"command": REQUIRED_CHECKS[1], "exit_code": 0},
        ]
        handoff["blockers"] = ["pytest backend fails on the models test and needs the Architect"]
        result = submit_and_check(team, handoff)
        assert result["state"] == "Blocked"
        assert result["exit_code"] == 1
        assert stored_handoff(team)["state"] == "Blocked"

    def test_a_failed_required_check_without_a_blocker_is_refused(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        write_runs(team, [a_run(REQUIRED_CHECKS[0], 1, team["tip"]), a_run(REQUIRED_CHECKS[1], 0, team["tip"])])
        handoff = a_handoff(team)
        handoff["checks"] = [
            {"command": REQUIRED_CHECKS[0], "exit_code": 1},
            {"command": REQUIRED_CHECKS[1], "exit_code": 0},
        ]
        result = submit_and_check(team, handoff)
        assert result["state"] == "Refused"
        assert REQUIRED_CHECKS[0] in str(result["reason"])

    def test_a_refused_write_that_no_blocker_names_is_refused(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        write_refused_writes(team, [a_refused_write("frontend/app.vue", "Frontend Engineer")])
        result = submit_and_check(team, a_handoff(team))
        assert result["state"] == "Refused"
        assert "frontend/app.vue" in str(result["reason"])

    def test_a_refused_write_named_in_a_blocker_makes_the_handoff_blocked(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        write_refused_writes(team, [a_refused_write("frontend/app.vue", "Frontend Engineer")])
        handoff: JsonTypes.Object = a_handoff(team)
        handoff["blockers"] = ["Edit of frontend/app.vue was refused, the Frontend Engineer owns it"]
        result = submit_and_check(team, handoff)
        assert result["state"] == "Blocked"
        assert result["exit_code"] == 1
