from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from tests.harness.work_contract.check.helpers import (
    BACKEND,
    EVIDENCE,
    a_contract,
    a_task,
    run_check,
)


class TestContractFields:
    def test_a_valid_contract_has_no_error(self) -> None:
        assert run_check(a_contract())["errors"] == []

    def test_twenty_criteria_are_accepted(self) -> None:
        contract = a_contract()
        contract["acceptance_criteria"] = [
            {"id": f"AC{n}", "text": "It works.", "check": "uv run pytest", "tasks": ["K01"]} for n in range(20)
        ]
        assert run_check(contract)["errors"] == []

    @pytest.mark.parametrize("count", [0, 21])
    def test_a_number_of_criteria_outside_one_to_twenty_is_an_error(self, count: int) -> None:
        contract = a_contract()
        contract["acceptance_criteria"] = [
            {"id": f"AC{n}", "text": "It works.", "check": "uv run pytest", "tasks": ["K01"]} for n in range(count)
        ]
        assert run_check(contract)["errors"]

    @pytest.mark.parametrize("role", ["", "Janitor"])
    def test_a_task_with_an_empty_or_unknown_role_is_an_error(self, role: str) -> None:
        contract = a_contract()
        contract["tasks"][1]["role"] = role
        assert run_check(contract)["errors"]

    def test_a_task_without_a_role_is_an_error(self) -> None:
        contract = a_contract()
        del contract["tasks"][1]["role"]
        assert run_check(contract)["errors"]

    def test_a_dependency_on_an_unknown_task_is_an_error(self) -> None:
        contract = a_contract()
        contract["tasks"][1]["depends_on"] = ["K99"]
        assert run_check(contract)["errors"]

    def test_a_dependency_cycle_is_an_error(self) -> None:
        contract = a_contract()
        contract["tasks"][0]["depends_on"] = ["K02"]
        assert run_check(contract)["errors"]

    def test_a_longer_dependency_cycle_is_an_error(self) -> None:
        contract = a_contract()
        contract["file_ownership"][BACKEND].append("src/b.py")
        contract["tasks"].append(a_task("K03", BACKEND, ["src/b.py"], depends_on=["K02"]))
        contract["tasks"][0]["depends_on"] = ["K03"]
        assert run_check(contract)["errors"]

    def test_empty_required_checks_are_an_error(self) -> None:
        contract = a_contract()
        contract["required_checks"] = []
        assert run_check(contract)["errors"]

    @pytest.mark.parametrize("missing", EVIDENCE)
    def test_handoff_evidence_missing_an_item_is_an_error(self, missing: str) -> None:
        contract = a_contract()
        contract["handoff_evidence"] = [item for item in EVIDENCE if item != missing]
        assert run_check(contract)["errors"]

    @pytest.mark.parametrize("commit", ["", "   "])
    def test_an_empty_starting_commit_is_an_error(self, commit: str) -> None:
        contract = a_contract()
        contract["starting_commit"] = commit
        assert run_check(contract)["errors"]

    def test_an_error_adds_no_flag(self) -> None:
        contract = a_contract()
        contract["required_checks"] = []
        assert run_check(contract)["flags"] == []
