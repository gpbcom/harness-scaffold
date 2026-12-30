from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.board.release.definition.exception import SEReleaseDefinitionPageUnreadable
from hscaffold.module.board.release.definition.page.page import ReleasePageFile


class TestReleasePageFile:
    DEFAULT_PAGE = "docs/specs/00-vision/roadmap/releases.md"
    CONFIGURED_PAGE = "docs/releases-of-demo.md"
    HEADER = "| Version | Name | Reached when | Artefacts |\n| --- | --- | --- | --- |\n"

    @staticmethod
    def config(definitions_file: Optional[str] = None) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        if definitions_file is not None:
            data["release"] = {"definitions-file": definitions_file}
        return HarnessConfig.model_validate(data)

    @staticmethod
    def page(root: Path, content: bytes, relative: str = DEFAULT_PAGE) -> ReleasePageFile:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return ReleasePageFile(root, TestReleasePageFile.config())

    @staticmethod
    def cells(page: ReleasePageFile) -> List[Tuple[int, str, str, str, str]]:
        rows = page.rows()
        assert rows is not None
        return [(row.line, row.version, row.name, row.reached_when, row.artefacts) for row in rows]

    def test_the_headers_are_the_four_columns_of_the_page(self) -> None:
        assert ReleasePageFile.HEADERS == ("Version", "Name", "Reached when", "Artefacts")

    @pytest.mark.parametrize(
        ("definitions_file", "expected"), [(None, DEFAULT_PAGE), (CONFIGURED_PAGE, CONFIGURED_PAGE)]
    )
    def test_the_page_is_the_default_one_unless_configured(
        self, tmp_path: Path, definitions_file: Optional[str], expected: str
    ) -> None:
        page = ReleasePageFile(tmp_path, self.config(definitions_file))

        assert page.path() == tmp_path / expected
        assert page.relative() == expected

    def test_the_rows_are_read_from_the_configured_page(self, tmp_path: Path) -> None:
        path = tmp_path / self.CONFIGURED_PAGE
        path.parent.mkdir(parents=True)
        path.write_text(f"{self.HEADER}| 1.0.0 | First | P9 | all |\n", encoding="utf-8")
        page = ReleasePageFile(tmp_path, self.config(self.CONFIGURED_PAGE))

        assert page.exists()
        assert self.cells(page) == [(3, "1.0.0", "First", "P9", "all")]

    def test_a_missing_page_does_not_exist(self, tmp_path: Path) -> None:
        assert not ReleasePageFile(tmp_path, self.config()).exists()

    def test_a_folder_in_the_place_of_the_page_does_not_exist(self, tmp_path: Path) -> None:
        (tmp_path / self.DEFAULT_PAGE).mkdir(parents=True)

        assert not ReleasePageFile(tmp_path, self.config()).exists()

    def test_a_written_page_exists(self, tmp_path: Path) -> None:
        assert self.page(tmp_path, self.HEADER.encode("utf-8")).exists()

    @pytest.mark.parametrize(
        "text",
        [
            "",
            "# Releases\n\nNo table yet.\n",
            "| Version | Name | Reached when |\n| --- | --- | --- |\n| 1.0.0 | First | P9 |\n",
            "| Name | Version | Reached when | Artefacts |\n| --- | --- | --- | --- |\n| First | 1.0.0 | P9 | all |\n",
        ],
    )
    def test_a_page_without_a_table_of_the_four_columns_gives_no_rows_at_all(self, tmp_path: Path, text: str) -> None:
        assert self.page(tmp_path, text.encode("utf-8")).rows() is None

    def test_a_table_with_only_its_header_and_separator_has_no_row(self, tmp_path: Path) -> None:
        assert self.page(tmp_path, self.HEADER.encode("utf-8")).rows() == []

    def test_every_data_row_has_its_line_and_its_stripped_cells(self, tmp_path: Path) -> None:
        text = (
            "# Releases\n"
            "\n"
            f"{self.HEADER}"
            "|  1.0.0  |  First public release  |  P9  |  pypi-package, binaries  |\n"
            "| 1.1.0 | Second | [T2.04](../t2-04.md), T2.05 | none |\n"
        )

        assert self.cells(self.page(tmp_path, text.encode("utf-8"))) == [
            (5, "1.0.0", "First public release", "P9", "pypi-package, binaries"),
            (6, "1.1.0", "Second", "[T2.04](../t2-04.md), T2.05", "none"),
        ]

    def test_the_header_cells_are_stripped_and_an_aligned_separator_is_skipped(self, tmp_path: Path) -> None:
        text = (
            "|   Version   |Name|  Reached when  |Artefacts   |\n|:---|:---:|---:|---|\n| 1.0.0 | First | P9 | all |\n"
        )

        assert self.cells(self.page(tmp_path, text.encode("utf-8"))) == [(3, "1.0.0", "First", "P9", "all")]

    @pytest.mark.parametrize(
        ("row", "expected"),
        [
            ("| 1.0.0 |", (3, "1.0.0", "", "", "")),
            ("| 1.0.0 | First |", (3, "1.0.0", "First", "", "")),
            ("| 1.0.0 | First | P9 |", (3, "1.0.0", "First", "P9", "")),
        ],
    )
    def test_a_row_with_fewer_cells_is_padded_with_empty_cells(
        self, tmp_path: Path, row: str, expected: Tuple[int, str, str, str, str]
    ) -> None:
        page = self.page(tmp_path, f"{self.HEADER}{row}\n".encode())

        assert self.cells(page) == [expected]

    def test_a_row_with_more_cells_keeps_only_the_first_four(self, tmp_path: Path) -> None:
        text = f"{self.HEADER}| 1.0.0 | First | P9 | all | extra | more |\n"

        assert self.cells(self.page(tmp_path, text.encode("utf-8"))) == [(3, "1.0.0", "First", "P9", "all")]

    def test_the_table_ends_at_the_first_line_that_does_not_start_with_a_pipe(self, tmp_path: Path) -> None:
        text = f"{self.HEADER}| 1.0.0 | First | P9 | all |\n\n| 2.0.0 | Stray | P10 | all |\n"

        assert self.cells(self.page(tmp_path, text.encode("utf-8"))) == [(3, "1.0.0", "First", "P9", "all")]

    def test_windows_line_ends_give_the_same_rows(self, tmp_path: Path) -> None:
        text = f"# Releases\n\n{self.HEADER}| 1.0.0 | First | P9 | all |\n| 1.1.0 | Second | E3.1 | none |\n"
        unix = self.cells(self.page(tmp_path / "unix", text.encode("utf-8")))
        windows = self.cells(self.page(tmp_path / "windows", text.replace("\n", "\r\n").encode("utf-8")))

        assert windows == unix
        assert unix == [(5, "1.0.0", "First", "P9", "all"), (6, "1.1.0", "Second", "E3.1", "none")]

    def test_the_table_is_found_by_its_headers_after_other_text_and_another_table(self, tmp_path: Path) -> None:
        text = (
            "# Releases\n"
            "\n"
            "Some text about the releases.\n"
            "\n"
            "| Version | Meaning |\n"
            "| --- | --- |\n"
            "| 0.x | Preview |\n"
            "\n"
            f"{self.HEADER}"
            "| 1.0.0 | First | P9 | all |\n"
        )

        assert self.cells(self.page(tmp_path, text.encode("utf-8"))) == [(11, "1.0.0", "First", "P9", "all")]

    def test_reading_a_missing_page_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEReleaseDefinitionPageUnreadable):
            ReleasePageFile(tmp_path, self.config()).rows()

    def test_reading_a_page_that_is_not_utf_8_is_refused(self, tmp_path: Path) -> None:
        page = self.page(tmp_path, self.HEADER.encode("utf-8") + b"| 1.0.0 | \xff\xfe | P9 | all |\n")

        with pytest.raises(SEReleaseDefinitionPageUnreadable):
            page.rows()

    def test_reading_a_folder_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / self.DEFAULT_PAGE).mkdir(parents=True)

        with pytest.raises(SEReleaseDefinitionPageUnreadable):
            ReleasePageFile(tmp_path, self.config()).rows()
