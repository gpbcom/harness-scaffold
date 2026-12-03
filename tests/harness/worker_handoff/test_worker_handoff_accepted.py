from __future__ import annotations

import json
from pathlib import Path

from tests.harness.worker_handoff.helpers import (
    ROLE,
    TICKET,
    a_handoff,
    a_team,
    accepted,
    branch_commits,
    check,
    run,
    submit,
)


class TestWorkerHandoffAccepted:
    def test_a_submitted_handoff_is_stored_with_its_number_and_state(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        repository, worktree = team["repository"], team["worktree"]
        done = submit(repository, a_handoff(repository, worktree))
        assert done.returncode == 0
        assert json.loads(done.stdout) == {"role": ROLE, "number": 1, "state": "Submitted"}

    def test_nothing_is_accepted_before_a_check(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        repository, worktree = team["repository"], team["worktree"]
        submit(repository, a_handoff(repository, worktree))
        assert accepted(repository) == []

    def test_an_accepted_handoff_is_listed_with_its_commits(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        repository, worktree = team["repository"], team["worktree"]
        submit(repository, a_handoff(repository, worktree))
        assert check(repository).returncode == 0
        assert accepted(repository) == [{"role": ROLE, "number": 1, "commits": branch_commits(repository)}]
        assert run(repository, "accepted", "--ticket", TICKET).returncode == 0
