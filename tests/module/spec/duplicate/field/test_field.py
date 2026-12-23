from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.module.spec.duplicate.field.field import EntityFields
from hscaffold.module.spec.tree.document.document import SpecDocument


class TestEntityFields:
    HEADER = "| Field | Type |\n| --- | --- |\n"

    def _names(self, body: str) -> List[str]:
        text = f"# 🗃️ E-F4-01 Invoice\n\n{body}"
        relative = "02-functional/f04-x/data/e-f4-01-invoice.md"
        return EntityFields().names(SpecDocument(Path(relative), relative, text))

    def test_the_heading_is_fields(self) -> None:
        assert EntityFields.HEADING == "fields"

    def test_the_first_column_gives_the_names_in_table_order(self) -> None:
        body = f"## 🏷️ Fields\n\n{self.HEADER}| `total` | Number |\n| `buyer` | Text |\n| `date` | Date |\n"

        assert self._names(body) == ["total", "buyer", "date"]

    def test_backticks_spaces_and_case_are_set_aside(self) -> None:
        body = f"## 🏷️ Fields\n\n{self.HEADER}|   `Total`   | Number |\n| Buyer | Text |\n"

        assert self._names(body) == ["total", "buyer"]

    def test_a_repeated_name_appears_once(self) -> None:
        body = f"## 🏷️ Fields\n\n{self.HEADER}| `total` | Number |\n| `date` | Date |\n| `Total` | Text |\n"

        assert self._names(body) == ["total", "date"]

    def test_the_header_and_the_separator_rows_are_left_out(self) -> None:
        body = "## 🏷️ Fields\n\n| Field | Type |\n|:---|---:|\n| `total` | Number |\n"

        assert self._names(body) == ["total"]

    def test_text_before_the_table_is_skipped_and_only_the_first_table_is_read(self) -> None:
        body = (
            "## 🏷️ Fields\n\nThe fields of an invoice.\n\n"
            f"{self.HEADER}| `total` | Number |\n\nMore.\n\n{self.HEADER}| `other` | Text |\n"
        )

        assert self._names(body) == ["total"]

    def test_a_heading_with_no_icon_is_read(self) -> None:
        assert self._names(f"## Fields\n\n{self.HEADER}| `total` | Number |\n") == ["total"]

    @pytest.mark.parametrize(
        "body",
        [
            "",
            "## 🧭 Purpose\n\n| Field | Type |\n| --- | --- |\n| `total` | Number |\n",
            "## 🏷️ Fields\n\nNone.\n",
            "## 🏷️ Fields\n\nNone.\n\n## 🧬 Relations\n\n| Field | Type |\n| --- | --- |\n| `total` | Number |\n",
        ],
    )
    def test_a_page_with_no_section_or_no_table_in_it_has_no_fields(self, body: str) -> None:
        assert self._names(body) == []
