"""A failed test names its file, though the ticket did not change it (TKT-6).

In T7.08 a test the ticket had not changed failed on the ticket's code: its output named no changed file, so the
failure went to the folder ``tests``, which no task owns, no fix ran, and the run stopped after its fix rounds.
"""

from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from bootstrap_harness.checks.ticket_checks import TicketChecks

INVENTORY = "tests/module/spec/inventory/test_inventory.py"
BUILD = "tests/packaging/pypi/test_build.py"
CHANGED = ["src/hscaffold/conf/app.yaml"]
FAILURE = (
    "E       AssertionError: assert ['route', 'screen'] == ['route']\n"
    "E         Left contains one more item: 'screen'\n"
    "\n"
    f"{INVENTORY}:346: AssertionError\n"
)
SUMMARY = (
    "=========================== short test summary info ============================\n"
    f"FAILED {INVENTORY}::TestInventory::test_the_kinds_scanned - AssertionError: assert ['route', 'scr\n"
    f"FAILED {INVENTORY}::TestInventory::test_another - AssertionError\n"
    f"ERROR {BUILD} - ImportError: cannot import name 'Build'\n"
    "3 failed, 10 passed in 2.00s\n"
)


def failures_of(tmp_path: Path, name: str, out: str) -> List[str]:
    for path in (INVENTORY, BUILD):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text("", encoding="utf-8")
    checks = TicketChecks("T7.08", tmp_path, CHANGED, repository=tmp_path)
    checks.save(name, "$ uv run pytest tests", "cwd .", out)
    checks.judge(name, 1, out, "tests")
    return [str(failure["file"]) for failure in checks.failures]


class TestFailingTests:
    @pytest.mark.parametrize("name", ["pytest", "pytest harness", "pytest conventions"])
    def test_a_failed_test_the_ticket_did_not_change_is_named_once_for_each_file(
        self, tmp_path: Path, name: str
    ) -> None:
        assert failures_of(tmp_path, name, FAILURE + SUMMARY) == [INVENTORY, BUILD]

    def test_an_output_without_a_summary_names_the_file_of_its_location(self, tmp_path: Path) -> None:
        assert failures_of(tmp_path, "pytest", FAILURE) == [INVENTORY]

    def test_a_file_that_is_not_in_the_tree_leaves_the_folder(self, tmp_path: Path) -> None:
        assert failures_of(tmp_path, "pytest", "FAILED tests/test_gone.py::test_it - boom\n") == ["tests"]

    def test_a_changed_file_the_output_names_keeps_the_failure(self, tmp_path: Path) -> None:
        out = f"E   assert not ['{CHANGED[0]}']\n{SUMMARY}"

        assert failures_of(tmp_path, "pytest", out) == CHANGED
