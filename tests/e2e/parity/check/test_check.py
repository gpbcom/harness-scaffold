from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, ClassVar, Dict, List

# Third-party imports
import pytest

# First-party imports
from tests.e2e.parity.check.check import ParityCheck
from tests.e2e.parity.check.verdict import CheckVerdict
from tests.e2e.parity.checklist.checklist import ParityChecklist
from tests.e2e.parity.checklist.row import ChecklistRow
from tests.e2e.parity.inventory.inventory import BootstrapInventory
from tests.e2e.parity.inventory.item import InventoryItem


class TestParityCheck:
    SAMPLE_TEST_FILE: ClassVar[str] = "tests/e2e/parity/sample/test_sample.py"

    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {
            path.relative_to(root).as_posix(): path.read_bytes()
            for folder in (".claude", ".github", "docs")
            for path in sorted((root / folder).rglob("*"))
            if path.is_file()
        }

    def test_a_complete_page_gives_an_empty_verdict_that_is_not_held(
        self, sample_root: Path, complete_rows: List[ChecklistRow], write_page: Callable[[List[ChecklistRow]], Path]
    ) -> None:
        write_page(complete_rows)

        verdict = ParityCheck(sample_root).verdict()

        assert verdict == CheckVerdict(missing=[], stale=[], untested=[], undecided=[], failing=[])
        assert verdict.held is False
        assert verdict.lines() == []

    @pytest.mark.parametrize(
        ("dropped", "source", "item"),
        [
            (1, "rule", "TKT-2"),
            (2, "command", "tickets-approve"),
            (3, "script", ".claude/scripts/tickets/plan.py"),
        ],
    )
    def test_an_item_of_the_bootstrap_with_no_row_is_missing_and_named(
        self,
        sample_root: Path,
        complete_rows: List[ChecklistRow],
        write_page: Callable[[List[ChecklistRow]], Path],
        dropped: int,
        source: str,
        item: str,
    ) -> None:
        write_page(complete_rows[:dropped] + complete_rows[dropped + 1 :])

        verdict = ParityCheck(sample_root).verdict()

        assert verdict.missing == [InventoryItem(source=source, item=item)]
        assert verdict.lines() == [f"No row for {source} {item}."]
        assert verdict.held is True

    def test_a_row_whose_item_the_inventory_lacks_is_stale(
        self, sample_root: Path, complete_rows: List[ChecklistRow], write_page: Callable[[List[ChecklistRow]], Path]
    ) -> None:
        extra = complete_rows[0]._replace(line=9, item="TKT-9")
        write_page([*complete_rows, extra])

        verdict = ParityCheck(sample_root).verdict()

        assert verdict.stale == [extra]
        assert verdict.lines() == ["Line 9: rule TKT-9 is no item of the bootstrap."]
        assert verdict.held is True

    @pytest.mark.parametrize(
        ("test_file", "test"),
        [
            ("", "TestSample.test_it"),
            (SAMPLE_TEST_FILE, ""),
            ("tests/e2e/parity/sample/test_absent.py", "TestSample.test_it"),
            (SAMPLE_TEST_FILE, "TestAbsent.test_it"),
            (SAMPLE_TEST_FILE, "TestSample.test_absent"),
            (SAMPLE_TEST_FILE, "test_it"),
            (SAMPLE_TEST_FILE, "TestSample.test_it.more"),
            (SAMPLE_TEST_FILE, "TestSample."),
        ],
    )
    def test_a_row_naming_no_test_that_exists_is_untested_and_named_by_its_line(
        self,
        sample_root: Path,
        complete_rows: List[ChecklistRow],
        write_page: Callable[[List[ChecklistRow]], Path],
        test_file: str,
        test: str,
    ) -> None:
        broken = complete_rows[0]._replace(test_file=test_file, test=test)
        write_page([broken, *complete_rows[1:]])

        verdict = ParityCheck(sample_root).verdict()

        assert verdict.untested == [broken]
        assert verdict.lines() == ["Line 5: rule TKT-1 names no test that exists."]
        assert verdict.held is True

    @pytest.mark.parametrize(("why", "decision"), [("", "D34"), ("not needed", ""), ("", "")])
    def test_a_dropped_row_without_its_why_and_decision_is_undecided(
        self,
        sample_root: Path,
        complete_rows: List[ChecklistRow],
        write_page: Callable[[List[ChecklistRow]], Path],
        why: str,
        decision: str,
    ) -> None:
        dropped = complete_rows[0]._replace(state="dropped", why=why, decision=decision)
        write_page([dropped, *complete_rows[1:]])

        verdict = ParityCheck(sample_root).verdict()

        assert verdict.undecided == [dropped]
        assert verdict.lines() == ["Line 5: rule TKT-1 is dropped without its why and the owner's decision."]
        assert verdict.held is True

    def test_a_dropped_row_with_its_why_and_decision_is_not_undecided(
        self, sample_root: Path, complete_rows: List[ChecklistRow], write_page: Callable[[List[ChecklistRow]], Path]
    ) -> None:
        dropped = complete_rows[0]._replace(state="dropped", why="not needed", decision="D34")
        write_page([dropped, *complete_rows[1:]])

        verdict = ParityCheck(sample_root).verdict()

        assert verdict.undecided == []
        assert verdict.held is False

    def test_the_check_reads_the_page_and_the_bootstrap_of_its_root_by_default(
        self, sample_root: Path, complete_rows: List[ChecklistRow], write_page: Callable[[List[ChecklistRow]], Path]
    ) -> None:
        write_page(complete_rows[1:])
        injected = ParityCheck(
            sample_root,
            ParityChecklist(sample_root / ParityCheck.PAGE),
            BootstrapInventory(sample_root),
        )

        verdict = ParityCheck(sample_root).verdict()

        assert ParityCheck.PAGE == "docs/technical/parity.md"
        assert verdict == injected.verdict()
        assert verdict.missing == [InventoryItem(source="rule", item="TKT-1")]

    def test_a_run_changes_no_byte_of_the_bootstrap_or_the_documentation(
        self, sample_root: Path, complete_rows: List[ChecklistRow], write_page: Callable[[List[ChecklistRow]], Path]
    ) -> None:
        write_page(complete_rows[1:])
        before = self._snapshot(sample_root)

        ParityCheck(sample_root).verdict().lines()

        assert self._snapshot(sample_root) == before
