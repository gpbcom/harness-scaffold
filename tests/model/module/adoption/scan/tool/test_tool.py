from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.tool.exception import (
    SEInvalidToolFindingException,
    SEToolFindingInvalidFiles,
    SEToolFindingInvalidId,
    SEToolFindingInvalidName,
)
from hscaffold.model.module.adoption.scan.tool.tool import ToolFinding


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "id": "claude-code",
        "name": "Claude Code",
        "files": [{"path": "CLAUDE.md"}],
    }
    data.update(changes)
    return data


def a_tool(**changes: JsonValue) -> ToolFinding:
    return ToolFinding.model_validate(a_data(**changes))


class TestToolFinding:
    def test_defaults(self) -> None:
        finding = a_tool()
        assert finding.id == "claude-code"
        assert finding.name == "Claude Code"
        assert finding.files == [FileFinding(path="CLAUDE.md")]
        assert finding.files[0].file_count == 1

    @pytest.mark.parametrize("field", ["id", "name", "files"])
    def test_a_missing_required_key_is_located_at_its_key(self, field: str) -> None:
        data = a_data()
        del data[field]
        with pytest.raises(ValidationError) as caught:
            ToolFinding.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_full_valid_construction(self) -> None:
        finding = ToolFinding(
            id="claude-code",
            name="Claude Code",
            files=[FileFinding(path="CLAUDE.md"), FileFinding(path=".claude/", file_count=9, found_by="claude-code")],
        )
        assert [file.path for file in finding.files] == ["CLAUDE.md", ".claude/"]
        assert finding.files[1].file_count == 9

    def test_a_field_is_read_by_its_python_name_too(self) -> None:
        assert a_tool(name="Other").name == "Other"

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("id", "", SEToolFindingInvalidId),
            ("id", "  ", SEToolFindingInvalidId),
            ("id", 3, SEToolFindingInvalidId),
            ("name", "", SEToolFindingInvalidName),
            ("name", 3, SEToolFindingInvalidName),
            ("files", [], SEToolFindingInvalidFiles),
            ("files", None, SEToolFindingInvalidFiles),
            ("files", "CLAUDE.md", SEToolFindingInvalidFiles),
            ("files", [{"path": "../CLAUDE.md"}], SEToolFindingInvalidFiles),
            ("files", [{"path": "CLAUDE.md", "file-count": 0}], SEToolFindingInvalidFiles),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_tool(**{field: bad})

    def test_a_tool_with_no_file_is_refused(self) -> None:
        with pytest.raises(SEToolFindingInvalidFiles, match="Invalid files"):
            a_tool(files=[])

    def test_a_text_is_stripped(self) -> None:
        finding = a_tool(id=" claude-code ", name=" Claude Code ")
        assert finding.id == "claude-code"
        assert finding.name == "Claude Code"

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_tool().name = "Other"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_tool(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        for exception in (SEToolFindingInvalidId, SEToolFindingInvalidName, SEToolFindingInvalidFiles):
            assert issubclass(exception, SEInvalidToolFindingException)
        assert issubclass(SEInvalidToolFindingException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        finding = a_tool(files=[{"path": ".claude/", "file-count": 9, "found-by": "claude-code"}])
        dumped = finding.model_dump(by_alias=True)
        assert dumped["files"][0]["file-count"] == 9
        assert ToolFinding.model_validate(dumped) == finding
        assert ToolFinding.model_validate_json(finding.model_dump_json(by_alias=True)) == finding
