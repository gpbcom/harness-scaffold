from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, cast

import pytest
from pydantic import JsonValue

from tests.harness.worker_worktrees.helpers import (
    REVIEWER,
    TICKET,
    WORKING_ROLES,
    a_contract,
    add_commit,
    git,
    make_main,
    run,
    slug,
    start,
    start_json,
    write_contract,
)


def worktree_of(main: Path, role: str) -> Path:
    return main.parent / f"{main.name}-team" / TICKET / slug(role)


def branch_of(role: str) -> str:
    return f"team/{TICKET}/{slug(role)}"


def team_path(main: Path) -> Path:
    return main / ".git" / "erp" / TICKET / "team" / "team.json"


def worktree_paths(main: Path) -> List[str]:
    lines = git(main, "worktree", "list", "--porcelain").splitlines()
    return [line.removeprefix("worktree ") for line in lines if line.startswith("worktree ")]


def branches(main: Path) -> List[str]:
    return git(main, "branch", "--list", "team/*", "--format=%(refname:short)").splitlines()


class TestWorkerWorktrees:
    def test_three_roles_with_tasks_get_three_worktrees_from_the_starting_commit(self, tmp_path: Path) -> None:
        main = make_main(tmp_path)
        starting = git(main, "rev-parse", "HEAD")
        contract = write_contract(tmp_path, a_contract(starting))
        add_commit(main)
        answer = start_json(main, contract)
        assert answer["started"] is True
        assert answer["starting_commit"] == starting
        workers = cast(List[Dict[str, str]], answer["workers"])
        assert sorted(worker["role"] for worker in workers) == sorted(WORKING_ROLES)
        for worker in workers:
            assert Path(worker["worktree"]) == worktree_of(main, worker["role"])
            assert worker["branch"] == branch_of(worker["role"])
            assert git(Path(worker["worktree"]), "rev-parse", "HEAD") == starting
            assert git(Path(worker["worktree"]), "branch", "--show-current") == worker["branch"]

    def test_a_worker_never_starts_from_the_latest_head(self, tmp_path: Path) -> None:
        main = make_main(tmp_path)
        starting = git(main, "rev-parse", "HEAD")
        contract = write_contract(tmp_path, a_contract(starting))
        newer = add_commit(main)
        start_json(main, contract)
        for role in WORKING_ROLES:
            assert git(main, "rev-parse", branch_of(role)) == starting
            assert git(main, "rev-parse", branch_of(role)) != newer

    def test_no_two_roles_share_a_worktree_or_a_branch(self, tmp_path: Path) -> None:
        main = make_main(tmp_path)
        contract = write_contract(tmp_path, a_contract(git(main, "rev-parse", "HEAD")))
        workers = cast(List[Dict[str, str]], start_json(main, contract)["workers"])
        assert len({worker["worktree"] for worker in workers}) == len(workers) == 3
        assert len({worker["branch"] for worker in workers}) == len(workers)

    def test_the_code_reviewer_with_no_task_gets_no_worktree(self, tmp_path: Path) -> None:
        main = make_main(tmp_path)
        contract = write_contract(tmp_path, a_contract(git(main, "rev-parse", "HEAD")))
        answer = start_json(main, contract)
        assert answer["skipped"] == [REVIEWER]
        assert not worktree_of(main, REVIEWER).exists()
        assert branch_of(REVIEWER) not in branches(main)
        assert len(worktree_paths(main)) == 4

    def test_the_team_record_holds_the_contract_the_commit_and_every_role(self, tmp_path: Path) -> None:
        main = make_main(tmp_path)
        starting = git(main, "rev-parse", "HEAD")
        contract = write_contract(tmp_path, a_contract(starting))
        start_json(main, contract)
        record = json.loads(team_path(main).read_text(encoding="utf-8"))
        assert record["ticket"] == TICKET
        assert record["contract"] == {"path": str(contract), "version": 1}
        assert record["starting_commit"] == starting
        assert sorted(record["ownership"]) == sorted([*WORKING_ROLES, REVIEWER])
        assert record["ownership"][REVIEWER] == []
        assert record["ownership"]["Backend Engineer"] == ["backend/a.py"]
        assert sorted(record["roles"]) == sorted(WORKING_ROLES)
        assert record["created_at"]
        for role in WORKING_ROLES:
            entry = record["roles"][role]
            assert entry["slug"] == slug(role)
            assert entry["worktree"] == str(worktree_of(main, role))
            assert entry["branch"] == branch_of(role)
            assert entry["tasks"]
            assert "required_checks" in entry

    def test_each_worktree_holds_a_marker_with_its_ticket_and_role(self, tmp_path: Path) -> None:
        main = make_main(tmp_path)
        contract = write_contract(tmp_path, a_contract(git(main, "rev-parse", "HEAD")))
        start_json(main, contract)
        for role in WORKING_ROLES:
            own_git_dir = Path(git(worktree_of(main, role), "rev-parse", "--absolute-git-dir"))
            marker = json.loads((own_git_dir / "erp-team-role.json").read_text(encoding="utf-8"))
            assert marker == {"ticket": TICKET, "role": role}

    def test_the_status_command_prints_the_team_record(self, tmp_path: Path) -> None:
        main = make_main(tmp_path)
        contract = write_contract(tmp_path, a_contract(git(main, "rev-parse", "HEAD")))
        start_json(main, contract)
        result = run(main, "status", "--ticket", TICKET)
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout) == json.loads(team_path(main).read_text(encoding="utf-8"))

    def test_a_second_start_keeps_everything_and_creates_nothing(self, tmp_path: Path) -> None:
        main = make_main(tmp_path)
        contract = write_contract(tmp_path, a_contract(git(main, "rev-parse", "HEAD")))
        first = start_json(main, contract)
        record = team_path(main).read_text(encoding="utf-8")
        (worktree_of(main, "Backend Engineer") / "kept.txt").write_text("kept\n", encoding="utf-8")
        second = start_json(main, contract)
        assert first["started"] is True
        assert second["started"] is False
        assert second["workers"] == first["workers"]
        assert second["skipped"] == first["skipped"]
        assert team_path(main).read_text(encoding="utf-8") == record
        assert (worktree_of(main, "Backend Engineer") / "kept.txt").exists()
        assert len(worktree_paths(main)) == 4

    def test_a_team_record_with_another_starting_commit_is_refused(self, tmp_path: Path) -> None:
        main = make_main(tmp_path)
        starting = git(main, "rev-parse", "HEAD")
        contract = write_contract(tmp_path, a_contract(starting))
        team_path(main).parent.mkdir(parents=True)
        other = {"ticket": TICKET, "starting_commit": "0" * 40, "roles": {}}
        team_path(main).write_text(json.dumps(other), encoding="utf-8")
        result = start(main, contract)
        assert result.returncode == 1
        assert result.stderr.strip()
        assert worktree_paths(main) == [str(main)]
        assert branches(main) == []

    def test_an_existing_team_branch_at_another_commit_is_refused(self, tmp_path: Path) -> None:
        main = make_main(tmp_path)
        starting = git(main, "rev-parse", "HEAD")
        contract = write_contract(tmp_path, a_contract(starting))
        newer = add_commit(main)
        git(main, "branch", branch_of("Backend Engineer"), newer)
        result = start(main, contract)
        assert result.returncode == 1
        assert result.stderr.strip()
        assert worktree_paths(main) == [str(main)]
        assert git(main, "rev-parse", branch_of("Backend Engineer")) == newer

    @pytest.mark.parametrize("state", ["Draft", "Proposed", "Refused"])
    def test_a_contract_that_is_not_approved_is_refused(self, tmp_path: Path, state: str) -> None:
        main = make_main(tmp_path)
        contract = write_contract(tmp_path, a_contract(git(main, "rev-parse", "HEAD"), state))
        result = start(main, contract)
        assert result.returncode == 1
        assert result.stderr.strip()
        assert worktree_paths(main) == [str(main)]
        assert branches(main) == []
        assert not team_path(main).exists()

    def test_standard_output_holds_only_the_json_answer(self, tmp_path: Path) -> None:
        main = make_main(tmp_path)
        contract = write_contract(tmp_path, a_contract(git(main, "rev-parse", "HEAD")))
        answer: Dict[str, JsonValue] = json.loads(start(main, contract).stdout)
        assert sorted(answer) == ["skipped", "started", "starting_commit", "workers"]
