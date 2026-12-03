from __future__ import annotations

import json
from pathlib import Path

import pytest

from tests.harness.worker_handoff.helpers import (
    ROLE,
    SLUG,
    a_handoff,
    a_team,
    accepted,
    branch_commits,
    check,
    commit_file,
    read_json,
    submit,
    submit_and_check,
    team_folder,
    write_team_record,
)

BAD_SHA = "deadbeef" * 5


class TestWorkerHandoffCommits:
    def test_a_handoff_missing_a_commit_of_the_branch_is_refused_and_names_it(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        repository, worktree = team["repository"], team["worktree"]
        handoff = a_handoff(repository, worktree)
        commits = branch_commits(repository)
        handoff["commits"] = commits[:2]
        result = submit_and_check(repository, handoff)
        assert result["state"] == "Refused"
        assert result["exit_code"] == 1
        assert commits[2] in str(result["reason"])

    def test_a_listed_commit_that_is_not_on_the_branch_is_refused_and_named(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        repository, worktree = team["repository"], team["worktree"]
        handoff = a_handoff(repository, worktree)
        commits = branch_commits(repository)
        other = commit_file(repository, "elsewhere.txt", "elsewhere\n")
        handoff["commits"] = [*commits, other]
        result = submit_and_check(repository, handoff)
        assert result["state"] == "Refused"
        assert other in str(result["reason"])

    def test_commits_listed_out_of_order_are_refused(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        repository, worktree = team["repository"], team["worktree"]
        handoff = a_handoff(repository, worktree)
        commits = branch_commits(repository)
        handoff["commits"] = [commits[1], commits[0], commits[2]]
        result = submit_and_check(repository, handoff)
        assert result["state"] == "Refused"
        assert result["exit_code"] == 1

    def test_an_unresolvable_sha_is_refused_and_named(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        repository, worktree = team["repository"], team["worktree"]
        handoff = a_handoff(repository, worktree)
        commits = branch_commits(repository)
        handoff["commits"] = [commits[0], BAD_SHA, commits[2]]
        result = submit_and_check(repository, handoff)
        assert result["state"] == "Refused"
        assert BAD_SHA in str(result["reason"])

    def test_a_starting_commit_that_differs_from_the_record_is_refused_and_not_accepted(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        repository, worktree = team["repository"], team["worktree"]
        handoff = a_handoff(repository, worktree)
        handoff["starting_commit"] = branch_commits(repository)[0]
        result = submit_and_check(repository, handoff)
        assert result["state"] == "Refused"
        assert result["exit_code"] == 1
        assert accepted(repository) == []

    @pytest.mark.parametrize("field", ["worktree", "branch"])
    def test_a_worktree_or_a_branch_that_is_not_the_roles_is_refused(self, tmp_path: Path, field: str) -> None:
        team = a_team(tmp_path)
        repository, worktree = team["repository"], team["worktree"]
        handoff = a_handoff(repository, worktree)
        handoff[field] = str(tmp_path / "somewhere-else") if field == "worktree" else "team/T9.01/frontend-engineer"
        result = submit_and_check(repository, handoff)
        assert result["state"] == "Refused"
        assert str(handoff[field]) in str(result["reason"])

    def test_a_role_without_tasks_in_the_record_is_refused(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        repository, worktree = team["repository"], team["worktree"]
        record = read_json(team_folder(repository) / "team.json")
        roles = record["roles"]
        assert isinstance(roles, dict)
        roles[ROLE]["tasks"] = []
        write_team_record(repository, record)
        result = submit_and_check(repository, a_handoff(repository, worktree))
        assert result["state"] == "Refused"
        assert result["exit_code"] == 1

    def test_a_complete_handoff_is_accepted_and_listed_with_its_commits(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        repository, worktree = team["repository"], team["worktree"]
        result = submit_and_check(repository, a_handoff(repository, worktree))
        assert result["state"] == "Accepted"
        assert result["exit_code"] == 0
        assert result["reason"] == ""
        assert result["problems"] == []
        assert accepted(repository) == [{"role": ROLE, "number": 1, "commits": branch_commits(repository)}]

    def test_a_refused_handoff_then_a_corrected_one_is_accepted_and_both_stay_on_disk(self, tmp_path: Path) -> None:
        team = a_team(tmp_path)
        repository, worktree = team["repository"], team["worktree"]
        wrong = a_handoff(repository, worktree)
        wrong["commits"] = branch_commits(repository)[:2]
        assert submit_and_check(repository, wrong)["state"] == "Refused"
        submitted = submit(repository, a_handoff(repository, worktree), name="second.json")
        assert json.loads(submitted.stdout)["number"] == 2
        assert check(repository).returncode == 0
        folder = team_folder(repository) / SLUG / "handoffs"
        assert sorted(path.name for path in folder.iterdir()) == ["01.json", "02.json"]
        assert read_json(folder / "01.json")["state"] == "Refused"
        assert read_json(folder / "02.json")["state"] == "Accepted"
        assert [item["number"] for item in accepted(repository)] == [2]
