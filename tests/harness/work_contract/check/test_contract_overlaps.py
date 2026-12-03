from __future__ import annotations

# First-party imports
from tests.harness.work_contract.check.helpers import (
    ACCEPTED,
    BACKEND,
    FRONTEND,
    TESTER,
    a_contract,
    a_flag,
    run_check,
)


class TestContractOverlaps:
    def test_a_valid_contract_has_no_error_and_no_flag(self) -> None:
        result = run_check(a_contract())
        assert result["errors"] == []
        assert result["flags"] == []

    def test_a_path_under_two_roles_gives_one_overlap_flag(self) -> None:
        contract = a_contract()
        contract["file_ownership"][TESTER].append("src/a.py")
        flags = run_check(contract)["flags"]
        assert len(flags) == 1
        assert flags[0]["kind"] == "overlap"
        assert flags[0]["code"] == "overlap"
        assert flags[0]["subject"] == "src/a.py"
        assert flags[0]["roles"] == sorted([BACKEND, TESTER])

    def test_the_roles_of_an_overlap_are_both_roles_sorted(self) -> None:
        contract = a_contract()
        contract["file_ownership"][FRONTEND] = ["src/a.py"]
        flag = run_check(contract)["flags"][0]
        assert flag["roles"] == [BACKEND, FRONTEND]

    def test_two_overlapping_paths_give_two_flags(self) -> None:
        contract = a_contract()
        contract["file_ownership"][TESTER] = ["tests/test_a.py", "src/a.py", "src/b.py"]
        contract["file_ownership"][BACKEND] = ["src/a.py", "src/b.py"]
        flags = run_check(contract)["flags"]
        assert [flag["subject"] for flag in flags] == ["src/a.py", "src/b.py"]

    def test_an_overlap_can_never_be_accepted(self) -> None:
        contract = a_contract()
        contract["file_ownership"][TESTER].append("src/a.py")
        contract["flags"] = [a_flag("overlap", "src/a.py", ACCEPTED)]
        flags = run_check(contract)["flags"]
        assert len(flags) == 1
        assert flags[0]["accepted"] is None

    def test_an_overlap_is_not_a_gap(self) -> None:
        contract = a_contract()
        contract["file_ownership"][TESTER].append("src/a.py")
        assert {flag["kind"] for flag in run_check(contract)["flags"]} == {"overlap"}
