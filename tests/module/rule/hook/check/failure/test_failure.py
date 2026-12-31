from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.rule.hook.owner.owner import FailureOwners
from hscaffold.model.module.ticket.plan.holding.holding import TicketHolding
from hscaffold.module.rule.hook.check.failure.failure import FailureClassifier


class TestFailureClassifier:
    @pytest.fixture
    def owners(self) -> FailureOwners:
        return FailureOwners(
            own=["src/a.py", "src/pkg/mine.py"],
            other_files=["src/b.py", "tests/test_b.py"],
            open_tickets=[TicketHolding(ticket="T1.02", files=["src/c.py", "src/held", "src/a.py"])],
        )

    def _convention_output(self, *breaches: str) -> str:
        lines = [f"E         '{breach}'," for breach in breaches]
        return "\n".join(
            [
                "=================================== FAILURES ===================================",
                "_________________ TestFolderLimit.test_no_folder_is_too_full __________________",
                "",
                ">       assert breaches == []",
                "E       AssertionError: assert [",
                *lines,
                "E       ] == []",
                "",
                "tests/convention/shape/test_folder_limit.py:12: AssertionError",
                "=========================== short test summary info ============================",
            ]
        )

    @pytest.mark.parametrize(
        ("output", "paths"),
        [
            ("src/a.py:3: error: Incompatible types in assignment  [assignment]", ["src/a.py"]),
            ("tests/test_a.py:1:8: F401 [*] `os` imported but unused", ["tests/test_a.py"]),
            ("FAILED tests/test_a.py::TestA::test_it_works - assert 1 == 2", ["tests/test_a.py"]),
            ("ERROR tests/test_a.py", ["tests/test_a.py"]),
            (
                "src/b.py:9: error: Missing return  [return]\n"
                "src/a.py:1:1: I001 Import block is un-sorted\n"
                "src/b.py:12: error: Name is not defined  [name-defined]\n"
                "Found 3 errors in 2 files (checked 4 source files)",
                ["src/a.py", "src/b.py"],
            ),
            ("All checks passed!", []),
            ("", []),
        ],
    )
    def test_the_paths_of_a_failed_check_are_named_sorted_and_once(self, output: str, paths: List[str]) -> None:
        assert FailureClassifier().named_paths(output) == paths

    def test_the_quoted_paths_of_a_convention_failure_are_named(self) -> None:
        output = self._convention_output(
            "src/pkg/ holds six Python files", "tests/test_b.py:4 holds two classes", "src/b.py:1 has no import"
        )

        assert FailureClassifier().named_paths(output) == ["src/b.py", "src/pkg", "tests/test_b.py"]

    def test_the_quoted_paths_of_a_failure_outside_the_convention_tests_are_not_named(self) -> None:
        output = self._convention_output("src/b.py:1 is wrong").replace(
            "tests/convention/shape/test_folder_limit.py:12", "tests/module/test_folder.py:12"
        )

        assert FailureClassifier().named_paths(output) == []

    @pytest.mark.parametrize(
        ("path", "holder"),
        [
            ("src/a.py", None),
            ("src/pkg/mine.py", None),
            ("src/pkg", None),
            ("src", None),
            ("src/unheld.py", None),
            ("src/heldx.py", None),
            ("src/b.py", "another task"),
            ("tests/test_b.py", "another task"),
            ("src/c.py", "T1.02"),
            ("src/held", "T1.02"),
            ("src/held/deep/file.py", "T1.02"),
        ],
    )
    def test_the_holder_of_a_path_is_named_unless_it_is_the_worker_s_or_nobody_s(
        self, owners: FailureOwners, path: str, holder: Optional[str]
    ) -> None:
        assert FailureClassifier().holder(path, owners) == holder

    def test_failures_only_in_others_files_are_left_to_the_done_check(self, owners: FailureOwners) -> None:
        output = "src/c.py:2: error: Missing return  [return]\nsrc/b.py:9: error: Missing return  [return]"

        note = FailureClassifier().others_only(output, owners)

        assert note == "src/b.py (another task), src/c.py (T1.02): left to the done check."

    def test_a_convention_failure_is_judged_on_the_files_it_names_not_on_its_own(self, owners: FailureOwners) -> None:
        output = (
            self._convention_output("src/b.py:1 has no import")
            + "\nFAILED tests/convention/shape/test_folder_limit.py::TestFolderLimit::test_no_folder_is_too_full"
        )

        note = FailureClassifier().others_only(output, owners)

        assert note == "src/b.py (another task): left to the done check."

    @pytest.mark.parametrize(
        "output",
        [
            "src/b.py:9: error: Missing return  [return]\nsrc/a.py:1: error: Missing return  [return]",
            "src/b.py:9: error: Missing return  [return]\nsrc/unheld.py:1: error: Missing return  [return]",
            "FAILED tests/test_b.py::TestB::test_b\nFAILED tests/test_unheld.py::TestU::test_u",
            "Segmentation fault",
            "",
        ],
    )
    def test_a_failure_of_the_worker_or_of_nobody_blocks(self, owners: FailureOwners, output: str) -> None:
        assert FailureClassifier().others_only(output, owners) is None
