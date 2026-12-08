from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.setup.summaries.enums import SummaryGroupKind, SummaryStep
from hscaffold.models.setup.summaries.file_groups.exceptions import (
    SEInvalidSummaryFileGroupException,
    SESummaryFileGroupInvalidKind,
    SESummaryFileGroupInvalidPaths,
    SESummaryFileGroupInvalidSource,
    SESummaryFileGroupInvalidStep,
)
from hscaffold.models.setup.summaries.file_groups.summary_file_group import SummaryFileGroup


def valid(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"kind": "harness", "source": "harness", "step": "project"}
    data.update(changes)
    return data


class TestSummaryFileGroup:
    def test_defaults(self) -> None:
        group = SummaryFileGroup(kind=SummaryGroupKind.HARNESS, source="harness", step=SummaryStep.PROJECT)
        assert group.paths == []

    def test_full_valid_construction(self) -> None:
        group = SummaryFileGroup(
            kind=SummaryGroupKind.AI_TOOL,
            source=" claude-code ",
            step=SummaryStep.AI_TOOLS,
            paths=["CLAUDE.md", ".claude/settings.json"],
        )
        assert group.kind is SummaryGroupKind.AI_TOOL
        assert group.source == "claude-code"
        assert group.step is SummaryStep.AI_TOOLS
        assert group.paths == ["CLAUDE.md", ".claude/settings.json"]

    def test_none_becomes_the_default(self) -> None:
        assert SummaryFileGroup.model_validate(valid(paths=None)).paths == []

    @pytest.mark.parametrize(
        ("field", "value", "error"),
        [
            ("kind", "unknown", SESummaryFileGroupInvalidKind),
            ("kind", 5, SESummaryFileGroupInvalidKind),
            ("source", "", SESummaryFileGroupInvalidSource),
            ("source", "   ", SESummaryFileGroupInvalidSource),
            ("source", 5, SESummaryFileGroupInvalidSource),
            ("step", "unknown", SESummaryFileGroupInvalidStep),
            ("step", 5, SESummaryFileGroupInvalidStep),
            ("paths", "a.md", SESummaryFileGroupInvalidPaths),
            ("paths", ["/etc/a.md"], SESummaryFileGroupInvalidPaths),
            ("paths", ["../a.md"], SESummaryFileGroupInvalidPaths),
            ("paths", ["docs/../a.md"], SESummaryFileGroupInvalidPaths),
            ("paths", ["docs\\a.md"], SESummaryFileGroupInvalidPaths),
            ("paths", [""], SESummaryFileGroupInvalidPaths),
            ("paths", ["  "], SESummaryFileGroupInvalidPaths),
            ("paths", [5], SESummaryFileGroupInvalidPaths),
            ("paths", ["a.md", "a.md"], SESummaryFileGroupInvalidPaths),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, error: Type[SEInvalidModelException]) -> None:
        with pytest.raises(error):
            SummaryFileGroup.model_validate(valid(**{field: value}))

    def test_a_bad_value_is_an_invalid_summary_file_group_exception(self) -> None:
        with pytest.raises(SEInvalidSummaryFileGroupException):
            SummaryFileGroup.model_validate(valid(paths=["/a.md"]))

    def test_paths_are_stripped(self) -> None:
        assert SummaryFileGroup.model_validate(valid(paths=[" a.md "])).paths == ["a.md"]

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SummaryFileGroup.model_validate(valid(extra=1))

    def test_the_model_is_frozen(self) -> None:
        group = SummaryFileGroup.model_validate(valid())
        with pytest.raises(ValidationError):
            group.source = "other"

    def test_round_trip(self) -> None:
        group = SummaryFileGroup.model_validate(valid(kind="module", step="modules", paths=["a.md", "b/c.md"]))
        assert SummaryFileGroup.model_validate(group.model_dump()) == group
        assert SummaryFileGroup.model_validate_json(group.model_dump_json()) == group
