from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.module.rule.exception import SERuleDefinitionUnreadableError
from hscaffold.module.rule.index.page.page import RulePageFile

VALID: Dict[str, JsonValue] = {
    "id": "RULE-1",
    "scope": {"paths": ["src/**"], "languages": ["python"]},
    "severity": "warning",
    "examples": {"broken": "examples/RULE-1/broken.py", "clean": "examples/RULE-1/clean.py"},
    "enforcers": [
        {"kind": "command", "what": "The linter passes.", "command": {"line": "ruff check {file}"}},
        {"kind": "pattern", "what": "No print.", "pattern": {"expression": "print\\(", "presence": "forbidden"}},
    ],
}


def write_rule(folder: Path, rule_id: str, data: Dict[str, JsonValue]) -> Path:
    path = folder / f"{rule_id}.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


class TestDefinition:
    def test_the_definition_path_sits_beside_the_page(self, tmp_path: Path) -> None:
        assert RulePageFile().definition_path(tmp_path, "RULE-7") == tmp_path / "RULE-7.yaml"

    def test_a_missing_file_gives_none(self, tmp_path: Path) -> None:
        assert RulePageFile().read_definition(tmp_path / "RULE-1.yaml") is None

    def test_a_valid_file_gives_its_definition(self, tmp_path: Path) -> None:
        path = write_rule(tmp_path, "RULE-1", VALID)

        definition = RulePageFile().read_definition(path)

        assert isinstance(definition, RuleDefinition)
        assert definition.id == "RULE-1"
        assert len(definition.enforcers) == 2

    def test_a_second_read_gives_an_equal_result(self, tmp_path: Path) -> None:
        path = write_rule(tmp_path, "RULE-1", VALID)
        reader = RulePageFile()

        assert reader.read_definition(path) == reader.read_definition(path)

    def test_a_file_that_is_not_utf8_is_refused(self, tmp_path: Path) -> None:
        path = tmp_path / "RULE-1.yaml"
        path.write_bytes(b"id: \xff\xfe\n")

        with pytest.raises(SERuleDefinitionUnreadableError):
            RulePageFile().read_definition(path)

    def test_invalid_yaml_is_refused_with_its_file_and_line(self, tmp_path: Path) -> None:
        path = tmp_path / "RULE-1.yaml"
        path.write_text("id: RULE-1\nscope: ok\nexamples: [broken\nseverity: error\n", encoding="utf-8")

        with pytest.raises(SERuleDefinitionUnreadableError) as raised:
            RulePageFile().read_definition(path)

        assert "RULE-1.yaml" in str(raised.value)
        assert "line" in str(raised.value)

    def test_a_yaml_list_is_refused(self, tmp_path: Path) -> None:
        path = tmp_path / "RULE-1.yaml"
        path.write_text("- id: RULE-1\n- severity: error\n", encoding="utf-8")

        with pytest.raises(SERuleDefinitionUnreadableError):
            RulePageFile().read_definition(path)

    def test_a_definition_without_examples_is_refused(self, tmp_path: Path) -> None:
        data = {key: value for key, value in VALID.items() if key != "examples"}
        path = write_rule(tmp_path, "RULE-1", data)

        with pytest.raises(SERuleDefinitionUnreadableError):
            RulePageFile().read_definition(path)

    def test_an_id_that_differs_from_the_file_name_is_refused(self, tmp_path: Path) -> None:
        path = write_rule(tmp_path, "RULE-2", VALID)

        with pytest.raises(SERuleDefinitionUnreadableError):
            RulePageFile().read_definition(path)

    @pytest.mark.parametrize("content", ["", "null\n", "42\n", "just text\n"])
    def test_a_document_that_is_not_a_mapping_is_refused(self, tmp_path: Path, content: str) -> None:
        path = tmp_path / "RULE-1.yaml"
        path.write_text(content, encoding="utf-8")

        with pytest.raises(SERuleDefinitionUnreadableError):
            RulePageFile().read_definition(path)
