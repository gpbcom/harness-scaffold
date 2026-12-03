from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from tests.harness.repair.cycles.helpers import (
    BACKEND,
    BACKEND_FILE,
    FRONTEND,
    FRONTEND_FILE,
    OWNERSHIP,
    TICKET,
    UNOWNED_FILE,
    rejected_repo,
    repair,
    write_contract,
)


class TestRepairAssignment:
    def test_each_finding_goes_to_the_role_that_owns_its_file(self, tmp_path: Path) -> None:
        repo, contract = rejected_repo(tmp_path, [BACKEND_FILE, FRONTEND_FILE])
        code, out = repair(repo, "open", "--ticket", TICKET, "--contract", str(contract))
        assert code == 0
        assert out["assignments"] == {BACKEND: ["F1"], FRONTEND: ["F2"]}
        assert out["contract_change_requested"] is False
        code, started = repair(repo, "start", "--ticket", TICKET, "--contract", str(contract))
        assert code == 0
        assert started["start"] == {BACKEND: ["F1"], FRONTEND: ["F2"]}

    def test_a_finding_on_the_files_of_two_roles_is_split_between_them(self, tmp_path: Path) -> None:
        repo, contract = rejected_repo(tmp_path, [BACKEND_FILE])
        repair(repo, "open", "--ticket", TICKET, "--contract", str(contract))
        code, _ = repair(
            repo, "assign", "--ticket", TICKET, "--finding", "F1", "--file", BACKEND_FILE, "--file", FRONTEND_FILE
        )
        assert code == 0
        code, started = repair(repo, "start", "--ticket", TICKET, "--contract", str(contract))
        assert code == 0
        assert started["start"] == {BACKEND: ["F1"], FRONTEND: ["F1"]}

    def test_a_finding_in_a_file_no_role_owns_asks_for_a_contract_change_and_start_is_refused(
        self, tmp_path: Path
    ) -> None:
        repo, contract = rejected_repo(tmp_path, [UNOWNED_FILE])
        code, out = repair(repo, "open", "--ticket", TICKET, "--contract", str(contract))
        assert code == 0
        assert out["unowned"] == [UNOWNED_FILE]
        assert out["contract_change_requested"] is True
        code, started = repair(repo, "start", "--ticket", TICKET, "--contract", str(contract))
        assert code == 1
        assert "refused" in started

    def test_start_still_refuses_with_the_same_contract_version(self, tmp_path: Path) -> None:
        repo, contract = rejected_repo(tmp_path, [UNOWNED_FILE])
        repair(repo, "open", "--ticket", TICKET, "--contract", str(contract))
        same_version = write_contract(repo, version=1, ownership={**OWNERSHIP, "docs writer": ["docs/"]})
        code, started = repair(repo, "start", "--ticket", TICKET, "--contract", str(same_version))
        assert code == 1
        assert "refused" in started

    def test_start_passes_once_an_approved_contract_of_a_higher_version_owns_the_file(self, tmp_path: Path) -> None:
        repo, contract = rejected_repo(tmp_path, [UNOWNED_FILE])
        repair(repo, "open", "--ticket", TICKET, "--contract", str(contract))
        higher = write_contract(repo, version=2, ownership={**OWNERSHIP, "docs writer": ["docs/"]})
        code, started = repair(repo, "start", "--ticket", TICKET, "--contract", str(higher))
        assert code == 0
        assert started["cycle"] == 1
        assert started["start"] == {"docs writer": ["F1"]}

    def test_start_refuses_a_higher_version_contract_that_is_not_approved(self, tmp_path: Path) -> None:
        repo, contract = rejected_repo(tmp_path, [UNOWNED_FILE])
        repair(repo, "open", "--ticket", TICKET, "--contract", str(contract))
        draft = write_contract(repo, version=2, ownership={"docs writer": ["docs/"]}, state="Draft")
        code, started = repair(repo, "start", "--ticket", TICKET, "--contract", str(draft))
        assert code == 1
        assert "refused" in started

    def test_an_escalated_finding_goes_to_no_role(self, tmp_path: Path) -> None:
        repo, contract = rejected_repo(tmp_path, [BACKEND_FILE, FRONTEND_FILE])
        repair(repo, "open", "--ticket", TICKET, "--contract", str(contract))
        code, _ = repair(
            repo, "escalate", "--ticket", TICKET, "--finding", "F2", "--reason", "It contradicts decision D567."
        )
        assert code == 0
        code, started = repair(repo, "start", "--ticket", TICKET, "--contract", str(contract))
        assert code == 0
        assert started["start"] == {BACKEND: ["F1"]}
