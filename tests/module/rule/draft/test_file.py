from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.model.module.rule.draft.draft import RuleDraft
from hscaffold.module.rule.draft.exception import SERuleDraftUnreadableError
from hscaffold.module.rule.draft.file import RuleDraftFile

REQUIRED: Dict[str, JsonValue] = {
    "title": "No print",
    "statement": "Code never calls print.",
    "why": "A print leaves noise in the logs.",
    "check": "Search the source for print calls.",
    "enforcers": [
        {"kind": "pattern", "what": "No print.", "pattern": {"expression": "print\\(", "presence": "forbidden"}},
    ],
    "broken": {"name": "examples/broken.py", "text": "print('x')\n"},
    "clean": {"name": "examples/clean.py", "text": "x = 1\n"},
}

FULL: Dict[str, JsonValue] = {
    **REQUIRED,
    "scope": {"paths": ["src/**"], "languages": ["python"]},
    "severity": "warning",
    "enforcers": [
        {"kind": "command", "what": "The linter passes.", "command": {"line": "ruff check {file}"}},
        {"kind": "pattern", "what": "No print.", "pattern": {"expression": "print\\(", "presence": "forbidden"}},
    ],
}


def write_draft(folder: Path, data: Dict[str, JsonValue]) -> Path:
    path = folder / "draft.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


class TestRuleDraftFile:
    def test_a_full_draft_is_read_into_a_rule_draft(self, tmp_path: Path) -> None:
        path = write_draft(tmp_path, FULL)

        draft = RuleDraftFile().read(path)

        assert isinstance(draft, RuleDraft)
        assert draft.title == "No print"
        assert draft.scope.paths == ["src/**"]
        assert draft.scope.languages == ["python"]
        assert draft.severity.value == "warning"
        assert len(draft.enforcers) == 2
        assert draft.broken.name == "examples/broken.py"
        assert draft.clean.text == "x = 1\n"

    def test_a_draft_with_only_its_required_keys_is_read(self, tmp_path: Path) -> None:
        path = write_draft(tmp_path, REQUIRED)

        draft = RuleDraftFile().read(path)

        assert draft.statement == "Code never calls print."
        assert draft.severity.value == "error"
        assert len(draft.enforcers) == 1

    def test_a_second_read_gives_an_equal_result(self, tmp_path: Path) -> None:
        path = write_draft(tmp_path, FULL)
        reader = RuleDraftFile()

        assert reader.read(path) == reader.read(path)

    def test_a_missing_file_is_refused_with_its_path(self, tmp_path: Path) -> None:
        path = tmp_path / "draft.yaml"

        with pytest.raises(SERuleDraftUnreadableError) as raised:
            RuleDraftFile().read(path)

        assert "draft.yaml" in str(raised.value)

    def test_a_folder_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SERuleDraftUnreadableError):
            RuleDraftFile().read(tmp_path)

    def test_a_file_that_is_not_utf8_is_refused_with_its_path(self, tmp_path: Path) -> None:
        path = tmp_path / "draft.yaml"
        path.write_bytes(b"title: \xff\xfe\n")

        with pytest.raises(SERuleDraftUnreadableError) as raised:
            RuleDraftFile().read(path)

        assert "draft.yaml" in str(raised.value)

    def test_invalid_yaml_is_refused_with_its_path_and_line(self, tmp_path: Path) -> None:
        path = tmp_path / "draft.yaml"
        path.write_text("title: x\nscope: ok\nenforcers: [broken\nseverity: error\n", encoding="utf-8")

        with pytest.raises(SERuleDraftUnreadableError) as raised:
            RuleDraftFile().read(path)

        assert "draft.yaml" in raised.value.cause
        assert "at line" in raised.value.cause

    @pytest.mark.parametrize("content", ["", "null\n", "42\n", "just text\n", "- title: x\n- why: y\n"])
    def test_a_document_that_is_not_a_mapping_is_refused(self, tmp_path: Path, content: str) -> None:
        path = tmp_path / "draft.yaml"
        path.write_text(content, encoding="utf-8")

        with pytest.raises(SERuleDraftUnreadableError) as raised:
            RuleDraftFile().read(path)

        assert "draft.yaml" in raised.value.cause

    def test_an_unknown_key_is_refused_with_its_name(self, tmp_path: Path) -> None:
        path = write_draft(tmp_path, {**REQUIRED, "colour": "red"})

        with pytest.raises(SERuleDraftUnreadableError) as raised:
            RuleDraftFile().read(path)

        assert "draft.yaml" in raised.value.cause
        assert "colour" in raised.value.cause

    @pytest.mark.parametrize("field", ["title", "statement", "why", "check", "enforcers", "broken", "clean"])
    def test_a_draft_without_a_required_key_is_refused_with_its_field(self, tmp_path: Path, field: str) -> None:
        data = {key: value for key, value in REQUIRED.items() if key != field}
        path = write_draft(tmp_path, data)

        with pytest.raises(SERuleDraftUnreadableError) as raised:
            RuleDraftFile().read(path)

        assert "draft.yaml" in raised.value.cause
        assert field in raised.value.cause

    def test_a_refused_field_gives_its_reason_in_the_cause(self, tmp_path: Path) -> None:
        path = write_draft(tmp_path, {**REQUIRED, "severity": "dreadful"})

        with pytest.raises(SERuleDraftUnreadableError) as raised:
            RuleDraftFile().read(path)

        assert "draft.yaml" in raised.value.cause
        assert "severity" in raised.value.cause

    def test_a_refusal_writes_no_file(self, tmp_path: Path) -> None:
        path = tmp_path / "draft.yaml"
        path.write_text("- not a mapping\n", encoding="utf-8")
        before = sorted(item.name for item in tmp_path.iterdir())

        with pytest.raises(SERuleDraftUnreadableError):
            RuleDraftFile().read(path)

        assert sorted(item.name for item in tmp_path.iterdir()) == before
