from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.mcp.catalog.catalog import McpCatalog
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.module.mcp.catalog.catalog import McpCatalogSection
from hscaffold.module.mcp.exception import SEMcpCatalogUnreadable


class TestMcpCatalogSection:
    def _entry(self, **changes: JsonValue) -> Dict[str, JsonValue]:
        entry: Dict[str, JsonValue] = {
            "name": "board-show",
            "description": "Reads the board and changes nothing.",
            "operation": "board-show",
            "input-schema": {"type": "object"},
            "output-model": "BoardScreen",
            "untrusted": ["phases.*.title"],
        }
        entry.update(changes)
        return entry

    def _reader(self, folder: Path, text: str) -> McpCatalogSection:
        path = folder / "app.yaml"
        path.write_text(text, encoding="utf-8")
        return McpCatalogSection(AppConfigFile(path))

    def _of(self, folder: Path, document: JsonValue) -> McpCatalogSection:
        return self._reader(folder, yaml.safe_dump(document))

    def test_the_section_of_the_catalogue_is_mcp(self) -> None:
        assert McpCatalogSection.SECTION == "mcp"

    def test_the_tools_of_the_mcp_section_are_read(self, tmp_path: Path) -> None:
        second = self._entry(name="doctor", operation="doctor")
        catalog = self._of(tmp_path, {"mcp": {"tools": [self._entry(), second]}}).read()
        assert isinstance(catalog, McpCatalog)
        assert [tool.name for tool in catalog.tools] == ["board-show", "doctor"]
        assert catalog.tools[0].operation is McpOperation.BOARD_SHOW
        assert catalog.tools[0].input_schema.model_dump(by_alias=True) == {"type": "object"}
        assert catalog.tools[0].output_model == "BoardScreen"
        assert catalog.tools[0].untrusted == ["phases.*.title"]

    def test_a_file_without_the_mcp_section_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEMcpCatalogUnreadable):
            self._of(tmp_path, {"other": {"tools": [self._entry()]}}).read()

    @pytest.mark.parametrize(
        "changes",
        [
            {"operation": "ticket-approve"},
            {"name": "Board_Show"},
            {"input-schema": {"type": "string"}},
            {"writes": True},
        ],
    )
    def test_a_refused_entry_makes_the_catalogue_unreadable(
        self, tmp_path: Path, changes: Dict[str, JsonValue]
    ) -> None:
        with pytest.raises(SEMcpCatalogUnreadable):
            self._of(tmp_path, {"mcp": {"tools": [self._entry(**changes)]}}).read()

    @pytest.mark.parametrize("section", [{"tools": []}, {}, [], "board-show"])
    def test_a_section_that_is_no_catalogue_is_refused(self, tmp_path: Path, section: JsonValue) -> None:
        with pytest.raises(SEMcpCatalogUnreadable):
            self._of(tmp_path, {"mcp": section}).read()

    def test_two_tools_of_one_name_are_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEMcpCatalogUnreadable):
            self._of(tmp_path, {"mcp": {"tools": [self._entry(), self._entry()]}}).read()

    def test_a_file_that_is_not_yaml_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEMcpCatalogUnreadable):
            self._reader(tmp_path, "mcp: [unclosed\n").read()

    def test_a_missing_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEMcpCatalogUnreadable):
            McpCatalogSection(AppConfigFile(tmp_path / "absent.yaml")).read()
