from __future__ import annotations

from pathlib import Path
from typing import ClassVar, List

import pytest

from tests.e2e.parity.checklist.checklist import ParityChecklist
from tests.e2e.parity.checklist.row import ChecklistRow


class TestParityChecklist:
    HEADER_LINE: ClassVar[str] = "| Source | Item | Engine feature | Test file | Test | State | Why | Decision |"
    SEPARATOR_LINE: ClassVar[str] = "| --- | --- | --- | --- | --- | --- | --- | --- |"
    ROW_LINE: ClassVar[str] = "| rule | TKT-1 | tickets |  |  | carried |  |  |"

    def _page(self, folder: Path, lines: List[str]) -> Path:
        path = folder / "parity.md"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    def _table(self, rows: List[str]) -> List[str]:
        return [self.HEADER_LINE, self.SEPARATOR_LINE, *rows]

    def test_the_rows_of_the_table_are_read_in_page_order_with_their_line_numbers(self, tmp_path: Path) -> None:
        table = self._table(
            [
                "| rule |  `TKT-3`  | plan approval | `tests/e2e/parity/plan/test_opening.py` "
                "| `TestPlanOpening.test_a_plan_waits` | carried |  |  |",
                "|  command  | `tickets-approve` |  approval  |  |  | failing |   |   |",
                "| script | `.claude/scripts/tickets/plan.py` | planning |  |  | dropped "
                "| `replaced by the engine` |  D34  |",
            ]
        )
        lines = ["# Parity", "", "Every item of the bootstrap.", "", *table]

        rows = ParityChecklist(self._page(tmp_path, lines)).rows()

        assert rows == [
            ChecklistRow(
                line=7,
                source="rule",
                item="TKT-3",
                feature="plan approval",
                test_file="tests/e2e/parity/plan/test_opening.py",
                test="TestPlanOpening.test_a_plan_waits",
                state="carried",
                why="",
                decision="",
            ),
            ChecklistRow(
                line=8,
                source="command",
                item="tickets-approve",
                feature="approval",
                test_file="",
                test="",
                state="failing",
                why="",
                decision="",
            ),
            ChecklistRow(
                line=9,
                source="script",
                item=".claude/scripts/tickets/plan.py",
                feature="planning",
                test_file="",
                test="",
                state="dropped",
                why="replaced by the engine",
                decision="D34",
            ),
        ]

    def test_a_table_inside_a_fenced_code_block_is_ignored(self, tmp_path: Path) -> None:
        example = self._table(["| rule | TKT-99 | example |  |  | carried |  |  |"])
        lines = ["```markdown", *example, "```", "", *self._table([self.ROW_LINE])]

        rows = ParityChecklist(self._page(tmp_path, lines)).rows()

        assert [(row.line, row.item) for row in rows] == [(9, "TKT-1")]

    def test_a_table_with_another_header_is_skipped(self, tmp_path: Path) -> None:
        other = ["| State | Meaning |", "| --- | --- |", "| carried | The engine does it. |"]
        lines = [*other, "", *self._table([self.ROW_LINE])]

        rows = ParityChecklist(self._page(tmp_path, lines)).rows()

        assert [(row.line, row.item) for row in rows] == [(7, "TKT-1")]

    @pytest.mark.parametrize("ending", ["", "The table ends here."])
    def test_the_table_ends_at_the_first_line_that_does_not_start_with_a_pipe(
        self, tmp_path: Path, ending: str
    ) -> None:
        later = "| rule | TKT-2 | tickets |  |  | carried |  |  |"
        lines = [*self._table([self.ROW_LINE]), ending, later]

        rows = ParityChecklist(self._page(tmp_path, lines)).rows()

        assert [row.item for row in rows] == ["TKT-1"]

    def test_a_page_without_the_checklist_table_is_refused(self, tmp_path: Path) -> None:
        path = self._page(tmp_path, ["# Parity", "", "| State | Meaning |", "| --- | --- |"])

        with pytest.raises(ValueError, match=r"parity\.md"):
            ParityChecklist(path).rows()

    def test_a_missing_page_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            ParityChecklist(tmp_path / "parity.md").rows()

    @pytest.mark.parametrize(
        "row",
        [
            pytest.param("| hook | TKT-2 | tickets |  |  | carried |  |  |", id="unknown-source"),
            pytest.param("| rule | TKT-2 | tickets |  |  | done |  |  |", id="unknown-state"),
            pytest.param("| rule | TKT-2 | tickets |  |  | carried |  |", id="seven-cells"),
            pytest.param("| rule | `` | tickets |  |  | carried |  |  |", id="empty-item"),
            pytest.param("| rule | `TKT-1` | tickets |  |  | failing |  |  |", id="repeated-item"),
        ],
    )
    def test_a_wrong_row_is_refused_with_its_line_number(self, tmp_path: Path, row: str) -> None:
        path = self._page(tmp_path, ["# Parity", "", *self._table([self.ROW_LINE, row])])

        with pytest.raises(ValueError, match=r"line 6(?!\d)"):
            ParityChecklist(path).rows()
