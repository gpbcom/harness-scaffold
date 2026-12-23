from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, List, Tuple

# First-party imports
from hscaffold.module.setup.interview.catalog.coverage.coverage import CoverageFile


class TestCoverageFilePage:
    PAGE: ClassVar[Path] = (
        Path(__file__).resolve().parents[7]
        / "docs/specs/02-functional/f11-requirements-interview/technical-coverage.md"
    )

    def _page_rows(self) -> List[Tuple[str, int, str, List[str]]]:
        rows: List[Tuple[str, int, str, List[str]]] = []
        group = 0
        for line in self.PAGE.read_text(encoding="utf-8").splitlines():
            heading = re.match(r"^## (?:[^0-9A-Za-z ]+ )?([0-9]+)\. ", line)
            if heading:
                group = int(heading.group(1))
                continue
            if line.startswith("## "):
                group = 0
                continue
            if group == 0 or not line.startswith("|"):
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if cells[0] == "SimpleERP topic" or set(cells[0]) <= {"-", " "}:
                continue
            ids = re.findall(r"\[((?:FT|TT)-[0-9]+)\]", cells[2])
            rows.append((cells[0], group, cells[1].replace("`", ""), ids))
        return rows

    def test_the_rows_of_the_data_are_the_table_rows_of_the_page_in_order(self) -> None:
        shipped = [(row.topic, row.group, row.source, row.covered_by) for row in CoverageFile().load().rows]

        assert shipped == self._page_rows()

    def test_the_page_holds_the_rows_its_counts_state(self) -> None:
        groups = [row[1] for row in self._page_rows()]

        assert [groups.count(group) for group in (1, 2, 3, 4, 5)] == [143, 21, 108, 121, 179]

    def test_the_data_says_what_it_was_checked_against(self) -> None:
        assert CoverageFile().load().checked_against.strip() != ""
