from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from tests.harness.work_contract.check.helpers import (
    ACCEPTED,
    BACKEND,
    FRONTEND,
    TESTER,
    a_contract,
    a_flag,
    a_task,
    run_check,
)


class TestContractGaps:
    def test_a_study_note_file_no_role_owns_gives_an_unowned_file_gap(self) -> None:
        contract = a_contract()
        contract["study_note"]["files"].append("src/orphan.py")
        flags = run_check(contract)["flags"]
        assert [(f["kind"], f["code"], f["subject"]) for f in flags] == [("gap", "unowned-file", "src/orphan.py")]

    def test_a_task_file_no_role_owns_gives_an_unowned_file_gap(self) -> None:
        contract = a_contract()
        contract["tasks"][1]["files"].append("src/other.py")
        flags = run_check(contract)["flags"]
        assert [(f["code"], f["subject"]) for f in flags] == [("unowned-file", "src/other.py")]

    @pytest.mark.parametrize("tasks", [[], ["K99"]])
    def test_a_criterion_without_a_known_task_gives_a_gap(self, tasks: List[str]) -> None:
        contract = a_contract()
        contract["acceptance_criteria"][0]["tasks"] = tasks
        flags = run_check(contract)["flags"]
        assert [(f["kind"], f["code"], f["subject"]) for f in flags] == [("gap", "criterion-without-task", "AC1")]

    def test_a_criterion_with_an_empty_check_gives_a_gap(self) -> None:
        contract = a_contract()
        contract["acceptance_criteria"][0]["check"] = ""
        flags = run_check(contract)["flags"]
        assert [(f["kind"], f["code"], f["subject"]) for f in flags] == [("gap", "criterion-without-check", "AC1")]

    def test_a_bug_whose_first_task_is_not_a_failing_test_gives_a_gap(self) -> None:
        contract = a_contract("bug")
        contract["tasks"][0]["failing_test"] = False
        codes = [flag["code"] for flag in run_check(contract)["flags"]]
        assert codes == ["fix-not-test-first"]

    def test_a_bug_whose_first_task_is_not_a_test_engineer_task_gives_a_gap(self) -> None:
        contract = a_contract("bug")
        contract["tasks"].insert(0, a_task("K00", BACKEND, ["src/a.py"]))
        codes = [flag["code"] for flag in run_check(contract)["flags"]]
        assert "fix-not-test-first" in codes

    @pytest.mark.parametrize("role", [BACKEND, FRONTEND])
    def test_a_fix_that_does_not_depend_on_the_failing_test_gives_a_gap(self, role: str) -> None:
        contract = a_contract("bug")
        contract["file_ownership"] = {TESTER: contract["file_ownership"][TESTER], role: ["src/a.py"]}
        contract["tasks"][1] = a_task("K02", role, ["src/a.py"])
        codes = [flag["code"] for flag in run_check(contract)["flags"]]
        assert codes == ["fix-not-test-first"]

    def test_a_fix_that_depends_on_the_failing_test_transitively_is_test_first(self) -> None:
        contract = a_contract("bug")
        contract["file_ownership"][FRONTEND] = ["src/b.py"]
        contract["tasks"].append(a_task("K03", FRONTEND, ["src/b.py"], depends_on=["K02"]))
        contract["acceptance_criteria"][0]["tasks"].append("K03")
        assert run_check(contract)["flags"] == []

    def test_a_feature_needs_no_failing_test_first(self) -> None:
        contract = a_contract("feature")
        contract["tasks"][0]["failing_test"] = False
        assert run_check(contract)["flags"] == []

    def test_the_accepted_value_of_an_existing_gap_is_kept(self) -> None:
        contract = a_contract()
        contract["study_note"]["files"].append("src/orphan.py")
        contract["flags"] = [a_flag("unowned-file", "src/orphan.py", ACCEPTED)]
        flags = run_check(contract)["flags"]
        assert len(flags) == 1
        assert flags[0]["accepted"] == ACCEPTED

    def test_the_accepted_value_of_another_subject_is_not_borrowed(self) -> None:
        contract = a_contract()
        contract["study_note"]["files"].append("src/orphan.py")
        contract["flags"] = [a_flag("unowned-file", "src/elsewhere.py", ACCEPTED)]
        flags = run_check(contract)["flags"]
        assert flags[0]["accepted"] is None

    def test_a_gap_that_no_longer_holds_is_dropped(self) -> None:
        contract = a_contract()
        contract["flags"] = [a_flag("unowned-file", "src/orphan.py", ACCEPTED)]
        assert run_check(contract)["flags"] == []

    def test_the_flags_come_back_sorted_by_kind_code_and_subject(self) -> None:
        contract = a_contract()
        contract["file_ownership"][TESTER].append("src/a.py")
        contract["study_note"]["files"].extend(["src/z.py", "src/m.py"])
        contract["acceptance_criteria"][0]["check"] = ""
        flags = run_check(contract)["flags"]
        keys = [(f["kind"], f["code"], f["subject"]) for f in flags]
        assert keys == [
            ("gap", "criterion-without-check", "AC1"),
            ("gap", "unowned-file", "src/m.py"),
            ("gap", "unowned-file", "src/z.py"),
            ("overlap", "overlap", "src/a.py"),
        ]
