from __future__ import annotations

import json
import shlex
import shutil
from pathlib import Path
from typing import Dict, List, Tuple

from pydantic import JsonValue

from tests.harness.team_integration.helpers import (
    BACKEND_ENGINEER,
    BASE,
    FRONTEND_ENGINEER,
    INTEGRATION_BRANCH,
    SHARED_FILE,
    conflict_record,
    conflicting_roles,
    git,
    integrate,
    integration_record,
    make_repo,
    read_json,
    role_commits,
    worktree_paths,
    write_contract,
    write_handoff,
)


class TestTeamIntegrationConflict:
    def scenario(self, tmp_path: Path) -> Tuple[Path, Path, List[Path], Dict[str, List[str]], Path]:
        main = make_repo(tmp_path)
        folder = tmp_path / "work"
        folder.mkdir()
        marker = tmp_path / "check-ran.txt"
        contract, handoffs, shas = conflicting_roles(main, folder, [f"touch {shlex.quote(str(marker))}"])
        return main, contract, handoffs, shas, marker

    def revise(
        self,
        main: Path,
        contract: Path,
        handoffs: List[Path],
        shas: Dict[str, List[str]],
        version: int,
        state: str,
    ) -> Tuple[Path, List[Path]]:
        old = read_json(contract)
        start = str(old["starting_commit"])
        tasks: List[Dict[str, JsonValue]] = [dict(task) for task in old["tasks"]]  # type: ignore[union-attr]
        checks: List[str] = [str(check) for check in old["required_checks"]]  # type: ignore[union-attr]
        new_contract = write_contract(contract.parent, start, tasks, checks, version=version, state=state)
        new_handoffs: List[Path] = []
        for handoff in handoffs:
            record = read_json(handoff)
            role = str(record["role"])
            branch = str(record["branch"])
            commits = shas[role]
            if role == FRONTEND_ENGINEER:
                branch = "feature/team-T9.01-frontend-v2"
                extra = role_commits(main, branch, commits[0], [("Frontend: a page", {"page.txt": "page\n"})])
                commits = [commits[0], extra[0]]
            new_handoffs.append(write_handoff(contract.parent, role, branch, start, commits, version=version))
        return new_contract, new_handoffs

    def test_a_conflicting_pick_is_aborted_and_the_branch_keeps_the_clean_picks(self, tmp_path: Path) -> None:
        main, contract, handoffs, shas, _ = self.scenario(tmp_path)
        status = git(main, "status", "--porcelain")
        result = integrate(main, contract, handoffs)
        assert result.returncode == 1
        record = integration_record(main)
        assert record["result"] == "conflict"
        order = record["order"]
        assert [entry["result"] for entry in order] == ["applied", "applied", "applied", "aborted"]  # type: ignore[index]
        head = git(main, "rev-parse", INTEGRATION_BRANCH).strip()
        assert head == order[2]["commit"]  # type: ignore[index]
        assert order[2]["source_commit"] == shas[FRONTEND_ENGINEER][0]  # type: ignore[index]
        assert "<<<<<<<" not in git(main, "log", "-p", "--format=", INTEGRATION_BRANCH)
        assert git(main, "status", "--porcelain") == status
        assert worktree_paths(main) == [str(main)]

    def test_the_contract_is_back_to_draft_with_the_same_version(self, tmp_path: Path) -> None:
        main, contract, handoffs, _, _ = self.scenario(tmp_path)
        integrate(main, contract, handoffs)
        record = integration_record(main)
        assert record["contract_state"] == "Draft"
        assert record["candidate"] is None
        assert record["checks"] == []
        assert read_json(contract)["state"] == "Draft"
        assert read_json(contract)["version"] == 1

    def test_the_conflict_names_its_files_roles_and_commits(self, tmp_path: Path) -> None:
        main, contract, handoffs, shas, _ = self.scenario(tmp_path)
        integrate(main, contract, handoffs)
        for conflict in (integration_record(main)["conflict"], conflict_record(main)):
            assert isinstance(conflict, dict)
            assert conflict["files"] == [SHARED_FILE]
            assert sorted(conflict["roles"]) == sorted([BACKEND_ENGINEER, FRONTEND_ENGINEER])  # type: ignore[type-var]
            assert sorted(conflict["commits"]) == sorted(  # type: ignore[type-var]
                [shas[BACKEND_ENGINEER][0], shas[FRONTEND_ENGINEER][1]]
            )
            assert conflict["sent_to"] == "architect"

    def test_no_check_runs_after_a_conflict(self, tmp_path: Path) -> None:
        main, contract, handoffs, _, marker = self.scenario(tmp_path)
        integrate(main, contract, handoffs)
        assert not marker.exists()
        assert integration_record(main)["candidate"] is None

    def test_the_events_record_the_abort_and_the_return_to_draft(self, tmp_path: Path) -> None:
        main, contract, handoffs, _, _ = self.scenario(tmp_path)
        integrate(main, contract, handoffs)
        events = [event["event"] for event in integration_record(main)["events"]]  # type: ignore[union-attr]
        assert "pick_aborted" in events
        assert "contract_back_to_draft" in events

    def test_the_contract_sent_back_to_draft_loses_its_approval(self, tmp_path: Path) -> None:
        main, contract, handoffs, _, _ = self.scenario(tmp_path)
        integrate(main, contract, handoffs)
        assert read_json(contract)["approval"] is None

    def test_a_draft_set_to_approved_by_hand_is_refused(self, tmp_path: Path) -> None:
        main, contract, handoffs, _, _ = self.scenario(tmp_path)
        integrate(main, contract, handoffs)
        head = git(main, "rev-parse", INTEGRATION_BRANCH).strip()
        data = read_json(contract)
        data["state"] = "Approved"
        contract.write_text(json.dumps(data), encoding="utf-8")
        again = integrate(main, contract, handoffs)
        assert again.returncode == 1
        assert again.stderr.strip() != ""
        assert git(main, "rev-parse", INTEGRATION_BRANCH).strip() == head

    def test_running_again_with_the_same_files_is_refused(self, tmp_path: Path) -> None:
        main, contract, handoffs, _, _ = self.scenario(tmp_path)
        integrate(main, contract, handoffs)
        head = git(main, "rev-parse", INTEGRATION_BRANCH).strip()
        again = integrate(main, contract, handoffs)
        assert again.returncode == 1
        assert again.stderr.strip() != ""
        assert git(main, "rev-parse", INTEGRATION_BRANCH).strip() == head
        assert read_json(contract)["state"] == "Draft"

    def test_a_revised_contract_that_is_only_proposed_is_refused(self, tmp_path: Path) -> None:
        main, contract, handoffs, shas, _ = self.scenario(tmp_path)
        integrate(main, contract, handoffs)
        head = git(main, "rev-parse", INTEGRATION_BRANCH).strip()
        revised, new_handoffs = self.revise(main, contract, handoffs, shas, 2, "Proposed")
        again = integrate(main, revised, new_handoffs)
        assert again.returncode == 1
        assert git(main, "rev-parse", INTEGRATION_BRANCH).strip() == head
        assert read_json(revised)["state"] == "Proposed"

    def test_an_approved_revision_with_the_old_handoffs_is_refused(self, tmp_path: Path) -> None:
        main, contract, handoffs, shas, _ = self.scenario(tmp_path)
        integrate(main, contract, handoffs)
        head = git(main, "rev-parse", INTEGRATION_BRANCH).strip()
        old_folder = tmp_path / "old-handoffs"
        old_folder.mkdir()
        kept = [Path(shutil.copy(handoff, old_folder / handoff.name)) for handoff in handoffs]
        revised, _ = self.revise(main, contract, handoffs, shas, 2, "Approved")
        again = integrate(main, revised, kept)
        assert again.returncode == 1
        assert again.stderr.strip() != ""
        assert git(main, "rev-parse", INTEGRATION_BRANCH).strip() == head

    def test_an_approved_revision_keeps_the_earlier_picks_and_records_a_candidate(self, tmp_path: Path) -> None:
        main, contract, handoffs, shas, _ = self.scenario(tmp_path)
        develop = git(main, "rev-parse", BASE).strip()
        integrate(main, contract, handoffs)
        assert git(main, "rev-parse", BASE).strip() == develop
        kept = [entry["commit"] for entry in integration_record(main)["order"][:3]]  # type: ignore[index]
        revised, new_handoffs = self.revise(main, contract, handoffs, shas, 2, "Approved")
        again = integrate(main, revised, new_handoffs)
        assert again.returncode == 0, again.stderr
        record = integration_record(main)
        assert record["result"] == "candidate"
        assert record["contract_version"] == 2
        assert [entry["commit"] for entry in record["order"][:3]] == kept  # type: ignore[index]
        assert record["candidate"] == git(main, "rev-parse", INTEGRATION_BRANCH).strip()
        assert git(main, "rev-parse", BASE).strip() == develop
        assert worktree_paths(main) == [str(main)]
