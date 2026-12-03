from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from tests.harness.worker_handoff_evidence.helpers import (
    DEFAULT_FILES,
    a_handoff,
    a_team,
    git,
    stored_handoff,
    submit_and_check,
)


class TestWorkerHandoffFiles:
    def test_a_handoff_with_every_file_owned_and_every_check_at_zero_is_accepted(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        result = submit_and_check(team, a_handoff(team))
        assert result["state"] == "Accepted"
        assert result["exit_code"] == 0
        assert result["reason"] == ""
        assert result["problems"] == []
        assert result["checked_at"]
        assert stored_handoff(team)["state"] == "Accepted"

    def test_a_commit_changing_a_file_the_frontend_engineer_owns_is_refused(self, tmp_path: Path) -> None:
        team = a_team(tmp_path, [*DEFAULT_FILES, "frontend/app.vue"])
        result = submit_and_check(team, a_handoff(team))
        assert result["state"] == "Refused"
        assert result["exit_code"] == 1
        assert "frontend/app.vue" in str(result["reason"])
        assert "Frontend Engineer" in str(result["reason"])
        assert stored_handoff(team)["state"] == "Refused"

    def test_renaming_a_file_the_frontend_engineer_owns_into_the_backend_is_refused(self, tmp_path: Path) -> None:
        team = a_team(tmp_path, [])
        worktree = Path(team["worktree"])
        git(worktree, "mv", "frontend/app.vue", "backend/app.vue")
        git(worktree, "commit", "-m", "Move the front-end file")
        team["tip"] = git(worktree, "rev-parse", "HEAD")
        result = submit_and_check(team, a_handoff(team))
        assert result["state"] == "Refused"
        assert "frontend/app.vue" in str(result["reason"])
        assert "Frontend Engineer" in str(result["reason"])

    def test_a_changed_file_no_role_owns_is_refused(self, tmp_path: Path) -> None:
        team = a_team(tmp_path, [*DEFAULT_FILES, "docs/notes.md"])
        result = submit_and_check(team, a_handoff(team))
        assert result["state"] == "Refused"
        assert "docs/notes.md" in str(result["reason"])

    def test_a_changed_file_missing_from_the_handoff_is_refused_and_named(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        handoff = a_handoff(team)
        listed: List[str] = [name for name in DEFAULT_FILES if name != "backend/api.py"]
        handoff["changed_files"] = listed
        result = submit_and_check(team, handoff)
        assert result["state"] == "Refused"
        assert "backend/api.py" in str(result["reason"])

    def test_a_changed_file_the_branch_does_not_change_is_refused_and_named(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        handoff = a_handoff(team)
        handoff["changed_files"] = [*DEFAULT_FILES, "backend/ghost.py"]
        result = submit_and_check(team, handoff)
        assert result["state"] == "Refused"
        assert "backend/ghost.py" in str(result["reason"])

    @pytest.mark.parametrize("extra", ["frontend/app.vue", "docs/notes.md"])
    def test_a_refused_handoff_lists_the_file_among_its_problems(self, tmp_path: Path, extra: str) -> None:
        team = a_team(tmp_path, [*DEFAULT_FILES, extra])
        result = submit_and_check(team, a_handoff(team))
        problems = result["problems"]
        assert isinstance(problems, list)
        assert any(extra in str(problem) for problem in problems)
