from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, List

# First-party imports
from tests.e2e.parity.check.check import ParityCheck
from tests.e2e.parity.checklist.row import ChecklistRow


class TestParityHold:
    def test_a_failing_row_holds_the_removal_and_is_named(
        self, sample_root: Path, complete_rows: List[ChecklistRow], write_page: Callable[[List[ChecklistRow]], Path]
    ) -> None:
        failing = complete_rows[1]._replace(state="failing", feature="the plan approval")
        write_page([complete_rows[0], failing, *complete_rows[2:]])

        verdict = ParityCheck(sample_root).verdict()

        assert verdict.failing == [failing]
        assert verdict.held is True
        assert verdict.lines() == ["Line 6: rule TKT-2 fails, the engine lacks the plan approval."]

    def test_a_page_of_carried_rows_with_existing_tests_is_not_held(
        self, sample_root: Path, complete_rows: List[ChecklistRow], write_page: Callable[[List[ChecklistRow]], Path]
    ) -> None:
        write_page(complete_rows)

        verdict = ParityCheck(sample_root).verdict()

        assert verdict.failing == []
        assert verdict.held is False

    def test_several_findings_come_in_the_order_missing_stale_untested_undecided_failing(
        self, sample_root: Path, complete_rows: List[ChecklistRow], write_page: Callable[[List[ChecklistRow]], Path]
    ) -> None:
        first_rule, second_rule, command, _ = complete_rows
        rows = [
            first_rule._replace(state="failing", feature="the first feature"),
            second_rule._replace(state="dropped"),
            command._replace(test=""),
            first_rule._replace(item="TKT-9"),
            first_rule._replace(item="TKT-8", state="failing", feature="the last feature"),
        ]
        write_page(rows)

        verdict = ParityCheck(sample_root).verdict()

        assert verdict.held is True
        assert verdict.lines() == [
            "No row for script .claude/scripts/tickets/plan.py.",
            "Line 8: rule TKT-9 is no item of the bootstrap.",
            "Line 9: rule TKT-8 is no item of the bootstrap.",
            "Line 7: command tickets-approve names no test that exists.",
            "Line 6: rule TKT-2 is dropped without its why and the owner's decision.",
            "Line 5: rule TKT-1 fails, the engine lacks the first feature.",
            "Line 9: rule TKT-8 fails, the engine lacks the last feature.",
        ]
