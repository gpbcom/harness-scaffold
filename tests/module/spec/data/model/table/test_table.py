from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple

import pytest

from hscaffold.model.module.spec.data.model.field.field import DataField
from hscaffold.module.spec.data.model.table.table import EntityTable
from hscaffold.module.spec.tree.document.document import SpecDocument
from tests.module.spec.data.model.check.helpers import DataModelProject


class TestEntityTable:
    PAGE = (
        "# 🗃️ E-F1-01 Harness configuration\n"  # 1
        "\n"
        "## 🧭 Purpose\n"  # 3
        "\n"
        "| Other | Table |\n"  # 5
        "| --- | --- |\n"
        "| `ignored` | row |\n"  # 7
        "\n"
        "## 🏷️ Fields\n"  # 9
        "\n"
        "| Field | Type | Required | Rule | Example |\n"  # 11
        "| --- | --- | --- | --- | --- |\n"
        "| `project.name` | string | yes | Not empty | `acme` |\n"  # 13
        "| `project.site` | `url` | no | - | |\n"
        "| `git.host` | string | maybe |  | `github` |\n"  # 15
        "|  | string | yes | no name | |\n"
        "\n"
        "| Second | Table | Is | Left | Out |\n"  # 18
        "| --- | --- | --- | --- | --- |\n"
        "| `late` | string | yes | - | |\n"  # 20
        "\n"
        "## 🔗 Relations\n"  # 22
        "\n"
        "| `after` | string | yes | - | |\n"
    )

    def _document(self, tmp_path: Path, text: str, name: str = "e-f1-01-harness-configuration.md") -> SpecDocument:
        project = DataModelProject(tmp_path)
        path = project.write(f"{project.DATA}/{name}", text)
        return project.tree().add(path)

    def _rows(self, document: SpecDocument) -> List[Tuple[int, DataField]]:
        return EntityTable().fields(document)

    def test_the_fields_heading_is_the_word_fields(self) -> None:
        assert EntityTable.FIELDS_HEADING == "Fields"

    def test_the_name_is_the_title_without_its_icon_and_its_id(self, tmp_path: Path) -> None:
        assert EntityTable().name(self._document(tmp_path, self.PAGE)) == "Harness configuration"

    def test_the_name_of_a_project_page_is_read_from_its_title(self, tmp_path: Path) -> None:
        project = DataModelProject(tmp_path)
        document = project.tree().add(project.path(project.ENTITY_TWO))
        assert EntityTable().name(document) == "Setup step"

    def test_the_heading_line_is_the_line_of_the_fields_heading(self, tmp_path: Path) -> None:
        assert EntityTable().heading_line(self._document(tmp_path, self.PAGE)) == 9

    def test_the_heading_line_is_1_without_a_fields_heading(self, tmp_path: Path) -> None:
        document = self._document(tmp_path, "# 🗃️ E-F1-01 Name\n\n## 🧭 Purpose\n\nText.\n")
        assert EntityTable().heading_line(document) == 1

    def test_the_fields_are_the_rows_of_the_first_table_under_the_heading_with_their_lines(
        self, tmp_path: Path
    ) -> None:
        rows = self._rows(self._document(tmp_path, self.PAGE))
        assert [(line, field.name) for line, field in rows] == [
            (13, "project.name"),
            (14, "project.site"),
            (15, "git.host"),
        ]

    def test_the_type_is_read_with_its_backticks_stripped_and_the_rule_is_none_for_a_dash_or_nothing(
        self, tmp_path: Path
    ) -> None:
        rows = self._rows(self._document(tmp_path, self.PAGE))
        assert [(field.type, field.rule) for _, field in rows] == [
            ("string", "Not empty"),
            ("url", None),
            ("string", None),
        ]

    @pytest.mark.parametrize(("cell", "expected"), [("yes", True), ("no", False), ("maybe", True), ("No", False)])
    def test_required_is_false_only_for_no(self, tmp_path: Path, cell: str, expected: bool) -> None:
        head = "# 🗃️ E-F1-01 Name\n\n## 🏷️ Fields\n\n| Field | Type | Required | Rule |\n| --- | --- | --- | --- |\n"
        text = head + f"| `a` | string | {cell} | - |\n"
        rows = self._rows(self._document(tmp_path, text))
        assert [field.required for _, field in rows] == [expected]

    def test_a_row_the_data_field_refuses_is_skipped(self, tmp_path: Path) -> None:
        names = [field.name for _, field in self._rows(self._document(tmp_path, self.PAGE))]
        assert "" not in names
        assert len(names) == 3

    def test_a_page_without_a_fields_table_has_no_field(self, tmp_path: Path) -> None:
        document = self._document(tmp_path, "# 🗃️ E-F1-01 Name\n\n## 🏷️ Fields\n\nNone yet.\n\n## 🔗 Relations\n")
        assert self._rows(document) == []

    def test_a_page_without_a_fields_heading_has_no_field(self, tmp_path: Path) -> None:
        document = self._document(tmp_path, "# 🗃️ E-F1-01 Name\n\n## 🧭 Purpose\n\n| `a` | string | yes | - |\n")
        assert self._rows(document) == []

    def test_the_fields_of_a_project_page_are_those_of_its_table(self, tmp_path: Path) -> None:
        project = DataModelProject(tmp_path)
        document = project.tree().add(project.path(project.ENTITY_ONE))
        rows: List[Tuple[int, Optional[str]]] = [(line, field.name) for line, field in EntityTable().fields(document)]
        assert rows == [
            (project.row_line(project.ENTITY_ONE, "name"), "name"),
            (project.row_line(project.ENTITY_ONE, "port"), "port"),
        ]
        assert EntityTable().heading_line(document) == project.fields_line(project.ENTITY_ONE)
