from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.id.id import SpecId
from hscaffold.module.spec.exception import SESpecContentsUnparsable
from hscaffold.module.spec.page.navigation.navigation import SpecPageNavigation


class TestContents:
    HEAD = "# 📏 Business rules\n\nOne page per item.\n\n## Contents\n\n"
    TABLE = (
        "| | ID | Page | Status |\n"
        "|---|---|---|---|\n"
        "| 📏 | BR-F4-01 | [One](br-f4-01-one.md) | ✅ |\n"
        "| 📏 | BR-F4-02 | [Two](br-f4-02-two.md) | ✅ |\n"
    )
    NEW_ROW = "| 📏 | BR-F4-03 | [Three](br-f4-03-three.md) | ⬜ |\n"

    def _id(self) -> SpecId:
        return SpecId(prefix="BR", owner="F4", number=3)

    def _added(self, text: str) -> str:
        return SpecPageNavigation().listed(text, Path("README.md"), "📏", self._id(), "Three", "br-f4-03-three.md")

    def test_listed_ids_gives_the_second_cell_of_each_row_in_order(self) -> None:
        assert SpecPageNavigation().listed_ids(self.HEAD + self.TABLE, Path("README.md")) == ["BR-F4-01", "BR-F4-02"]

    def test_the_row_is_appended_after_the_last_row(self) -> None:
        text = self.HEAD + self.TABLE + "\n## Other\n\ntext\n"

        assert self._added(text) == self.HEAD + self.TABLE + self.NEW_ROW + "\n## Other\n\ntext\n"

    def test_the_row_is_appended_when_the_table_ends_the_text(self) -> None:
        assert self._added(self.HEAD + self.TABLE) == self.HEAD + self.TABLE + self.NEW_ROW

    def test_a_section_without_a_table_gets_the_header_the_rule_and_the_row(self) -> None:
        text = "# 📏 Business rules\n\n## Contents\n\nNothing yet.\n"

        assert self._added(text) == (
            "# 📏 Business rules\n\n## Contents\n\nNothing yet.\n\n"
            "| | ID | Page | Status |\n|---|---|---|---|\n" + self.NEW_ROW
        )

    def test_a_table_is_added_before_the_next_section(self) -> None:
        text = "## Contents\n\n## Next\n\ntext\n"

        result = self._added(text)

        assert result.index(self.NEW_ROW) < result.index("## Next")

    def test_no_contents_heading_is_refused_at_line_1(self) -> None:
        with pytest.raises(SESpecContentsUnparsable) as caught:
            SpecPageNavigation().listed_ids("# Title\n\nNo table.\n", Path("README.md"))

        assert "README.md:1" in caught.value.cause

    def test_adding_to_a_readme_with_no_contents_heading_is_refused(self) -> None:
        with pytest.raises(SESpecContentsUnparsable):
            self._added("# Title\n")

    def test_a_row_with_three_cells_is_refused_and_its_line_named(self) -> None:
        text = self.HEAD + self.TABLE + "| 📏 | BR-F4-03 | [Three](x.md) |\n"

        with pytest.raises(SESpecContentsUnparsable) as caught:
            SpecPageNavigation().listed_ids(text, Path("README.md"))

        assert "README.md:11" in caught.value.cause

    def test_adding_after_a_row_with_three_cells_is_refused(self) -> None:
        text = self.HEAD + self.TABLE + "| 📏 | BR-F4-03 | [Three](x.md) |\n"

        with pytest.raises(SESpecContentsUnparsable):
            self._added(text)
