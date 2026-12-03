from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
from pydantic import JsonValue

from tests.harness.team_integration.helpers import (
    BACKEND_ENGINEER,
    BASE,
    FRONTEND_ENGINEER,
    INTEGRATION_BRANCH,
    TEST_ENGINEER,
    TICKET,
    git,
    integrate,
    make_repo,
    role_commits,
    worktree_paths,
    write_contract,
    write_handoff,
)

NO_COMMIT = "0" * 40


class TestTeamIntegrationRefusals:
    def _scenario(
        self,
        tmp_path: Path,
        roles: Tuple[str, str] = (TEST_ENGINEER, BACKEND_ENGINEER),
        tasks: Optional[List[Dict[str, JsonValue]]] = None,
        contract_state: str = "Approved",
        handoff_state: str = "Accepted",
        handoff_version: int = 1,
        contract_start: Optional[str] = None,
        other_handoff_start: bool = False,
        with_second_handoff: bool = True,
        extra_role: Optional[str] = None,
        checked: bool = True,
    ) -> Tuple[Path, Path, List[Path]]:
        main = make_repo(tmp_path)
        start = git(main, "rev-parse", "HEAD").strip()
        first_shas = role_commits(main, "role/first", start, [("first", {"first.txt": "1\n"})])
        second_shas = role_commits(main, "role/second", start, [("second", {"second.txt": "2\n"})])
        handoff_start = start
        if other_handoff_start:
            handoff_start = role_commits(main, "role/other", start, [("other", {"other.txt": "o\n"})])[0]
        folder = tmp_path / "work"
        folder.mkdir()
        default_tasks: List[Dict[str, JsonValue]] = [
            {"id": "T0", "role": roles[0], "depends_on": []},
            {"id": "T1", "role": roles[1], "depends_on": ["T0"]},
        ]
        contract = write_contract(
            folder,
            contract_start or start,
            tasks if tasks is not None else default_tasks,
            ["true"],
            state=contract_state,
            checked=checked,
        )
        handoffs = [
            write_handoff(
                folder, roles[0], "role/first", handoff_start, first_shas, state=handoff_state, version=handoff_version
            )
        ]
        if with_second_handoff:
            handoffs.append(
                write_handoff(folder, roles[1], "role/second", handoff_start, second_shas, version=handoff_version)
            )
        if extra_role:
            handoffs.append(
                write_handoff(folder, extra_role, "role/first", handoff_start, first_shas, version=handoff_version)
            )
        return main, contract, handoffs

    def _snapshot(self, main: Path) -> Tuple[str, str, List[str]]:
        return (
            git(main, "rev-parse", BASE).strip(),
            git(main, "status", "--porcelain"),
            worktree_paths(main),
        )

    def _assert_nothing_created(
        self,
        main: Path,
        result: subprocess.CompletedProcess[str],
        before: Tuple[str, str, List[str]],
    ) -> None:
        assert result.returncode == 1
        assert result.stderr.strip() != ""
        assert git(main, "branch", "--list", INTEGRATION_BRANCH).strip() == ""
        assert not (main / ".git" / "erp" / TICKET / "team" / "integration.json").exists()
        assert self._snapshot(main) == before

    def _assert_refused(self, main: Path, contract: Path, handoffs: List[Path]) -> None:
        before = self._snapshot(main)
        result = integrate(main, contract, handoffs)
        self._assert_nothing_created(main, result, before)

    @pytest.mark.parametrize("state", ["Draft", "Proposed", "Refused", "Closed", "Abandoned"])
    def test_a_contract_that_is_not_approved_is_refused(self, tmp_path: Path, state: str) -> None:
        main, contract, handoffs = self._scenario(tmp_path, contract_state=state)
        self._assert_refused(main, contract, handoffs)

    @pytest.mark.parametrize("state", ["Submitted", "Refused", "Blocked", "Abandoned"])
    def test_a_handoff_that_is_not_accepted_is_refused(self, tmp_path: Path, state: str) -> None:
        main, contract, handoffs = self._scenario(tmp_path, handoff_state=state)
        self._assert_refused(main, contract, handoffs)

    def test_a_role_with_tasks_and_no_handoff_is_refused(self, tmp_path: Path) -> None:
        main, contract, handoffs = self._scenario(tmp_path, with_second_handoff=False)
        self._assert_refused(main, contract, handoffs)

    def test_a_handoff_from_another_starting_commit_is_refused(self, tmp_path: Path) -> None:
        main, contract, handoffs = self._scenario(tmp_path, other_handoff_start=True)
        self._assert_refused(main, contract, handoffs)

    def test_a_handoff_of_another_contract_version_is_refused(self, tmp_path: Path) -> None:
        main, contract, handoffs = self._scenario(tmp_path, handoff_version=2)
        self._assert_refused(main, contract, handoffs)

    def test_a_handoff_of_a_role_with_no_task_is_refused(self, tmp_path: Path) -> None:
        main, contract, handoffs = self._scenario(tmp_path, extra_role=FRONTEND_ENGINEER)
        self._assert_refused(main, contract, handoffs)

    def test_roles_that_depend_on_each_other_in_a_cycle_are_refused(self, tmp_path: Path) -> None:
        tasks: List[Dict[str, JsonValue]] = [
            {"id": "T1", "role": BACKEND_ENGINEER, "depends_on": ["T2"]},
            {"id": "T2", "role": FRONTEND_ENGINEER, "depends_on": ["T1"]},
        ]
        main, contract, handoffs = self._scenario(
            tmp_path, roles=(BACKEND_ENGINEER, FRONTEND_ENGINEER), tasks=tasks, checked=False
        )
        self._assert_refused(main, contract, handoffs)

    def test_a_starting_commit_that_does_not_exist_is_refused(self, tmp_path: Path) -> None:
        main, contract, handoffs = self._scenario(tmp_path, contract_start=NO_COMMIT)
        self._assert_refused(main, contract, handoffs)

    def test_an_approved_state_with_no_approval_record_is_refused(self, tmp_path: Path) -> None:
        main, contract, handoffs = self._scenario(tmp_path)
        data = json.loads(contract.read_text(encoding="utf-8"))
        data["approval"] = None
        contract.write_text(json.dumps(data), encoding="utf-8")
        self._assert_refused(main, contract, handoffs)

    def test_a_contract_changed_after_its_approval_is_refused(self, tmp_path: Path) -> None:
        main, contract, handoffs = self._scenario(tmp_path)
        data = json.loads(contract.read_text(encoding="utf-8"))
        data["required_checks"] = ["touch changed-after-approval"]
        contract.write_text(json.dumps(data), encoding="utf-8")
        self._assert_refused(main, contract, handoffs)
