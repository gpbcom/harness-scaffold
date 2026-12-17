from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.merge.enums import MergeHunkKind
from hscaffold.model.engine.managed.merge.hunk.exception import (
    SEInvalidMergeHunkException,
    SEMergeHunkInvalidBaseLines,
    SEMergeHunkInvalidEngineLines,
    SEMergeHunkInvalidKind,
    SEMergeHunkInvalidStartLine,
    SEMergeHunkInvalidTeamLines,
)
from hscaffold.model.engine.managed.merge.hunk.hunk import MergeHunk


class TestMergeHunk:
    def test_defaults(self) -> None:
        hunk = MergeHunk(kind=MergeHunkKind.MERGED, start_line=1)

        assert hunk.base_lines == []
        assert hunk.team_lines == []
        assert hunk.engine_lines == []
        assert MergeHunk.START_LINE_MIN == 1
        assert MergeHunk.model_fields["kind"].is_required()
        assert MergeHunk.model_fields["start_line"].is_required()

    def test_full_valid_construction(self) -> None:
        hunk = MergeHunk(
            kind=MergeHunkKind.OVERLAP,
            start_line=4,
            base_lines=["a\n"],
            team_lines=["b\n"],
            engine_lines=["c\n"],
        )

        assert hunk.kind is MergeHunkKind.OVERLAP
        assert hunk.start_line == 4
        assert hunk.base_lines == ["a\n"]
        assert hunk.team_lines == ["b\n"]
        assert hunk.engine_lines == ["c\n"]

    def test_none_becomes_the_default(self) -> None:
        hunk = MergeHunk.model_validate(
            {"kind": "merged", "start_line": 1, "base_lines": None, "team_lines": None, "engine_lines": None}
        )

        assert hunk.base_lines == []
        assert hunk.team_lines == []
        assert hunk.engine_lines == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "conflict", SEMergeHunkInvalidKind),
            ("kind", "", SEMergeHunkInvalidKind),
            ("kind", 5, SEMergeHunkInvalidKind),
            ("kind", None, SEMergeHunkInvalidKind),
            ("start_line", 0, SEMergeHunkInvalidStartLine),
            ("start_line", -3, SEMergeHunkInvalidStartLine),
            ("start_line", True, SEMergeHunkInvalidStartLine),
            ("start_line", "2", SEMergeHunkInvalidStartLine),
            ("start_line", 1.5, SEMergeHunkInvalidStartLine),
            ("start_line", None, SEMergeHunkInvalidStartLine),
            ("base_lines", "a\n", SEMergeHunkInvalidBaseLines),
            ("base_lines", [1], SEMergeHunkInvalidBaseLines),
            ("base_lines", ["a\n", None], SEMergeHunkInvalidBaseLines),
            ("team_lines", "a\n", SEMergeHunkInvalidTeamLines),
            ("team_lines", [1], SEMergeHunkInvalidTeamLines),
            ("team_lines", ["a\n", None], SEMergeHunkInvalidTeamLines),
            ("engine_lines", "a\n", SEMergeHunkInvalidEngineLines),
            ("engine_lines", [1], SEMergeHunkInvalidEngineLines),
            ("engine_lines", ["a\n", None], SEMergeHunkInvalidEngineLines),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"kind": "merged", "start_line": 1}
        data[field] = value

        with pytest.raises(exception):
            MergeHunk.model_validate(data)

    @pytest.mark.parametrize("value", [0, True])
    def test_a_start_line_of_zero_or_a_bool_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEMergeHunkInvalidStartLine):
            MergeHunk.model_validate({"kind": "merged", "start_line": value})

    @pytest.mark.parametrize(
        "exception",
        [
            SEMergeHunkInvalidBaseLines,
            SEMergeHunkInvalidEngineLines,
            SEMergeHunkInvalidKind,
            SEMergeHunkInvalidStartLine,
            SEMergeHunkInvalidTeamLines,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidMergeHunkException)
        assert issubclass(SEInvalidMergeHunkException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            MergeHunk.model_validate({"kind": "merged", "start_line": 1, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        hunk = MergeHunk(kind=MergeHunkKind.MERGED, start_line=1)

        with pytest.raises(ValidationError):
            hunk.start_line = 2

    def test_a_kind_value_string_becomes_the_member(self) -> None:
        assert MergeHunk.model_validate({"kind": "overlap", "start_line": 1}).kind is MergeHunkKind.OVERLAP

    def test_round_trip(self) -> None:
        hunk = MergeHunk(
            kind=MergeHunkKind.OVERLAP,
            start_line=2,
            base_lines=["a\n"],
            team_lines=["b\n"],
            engine_lines=["c\n"],
        )

        assert MergeHunk.model_validate(hunk.model_dump()) == hunk
        assert MergeHunk.model_validate_json(hunk.model_dump_json()) == hunk

    def test_a_merged_hunk_keeps_the_team_lines_when_the_team_changed(self) -> None:
        hunk = MergeHunk(
            kind=MergeHunkKind.MERGED, start_line=1, base_lines=["a\n"], team_lines=["b\n"], engine_lines=["a\n"]
        )

        assert hunk.kept_lines == ["b\n"]

    def test_a_merged_hunk_keeps_the_engine_lines_when_the_engine_changed(self) -> None:
        hunk = MergeHunk(
            kind=MergeHunkKind.MERGED, start_line=1, base_lines=["a\n"], team_lines=["a\n"], engine_lines=["c\n"]
        )

        assert hunk.kept_lines == ["c\n"]

    def test_an_overlap_keeps_the_team_lines(self) -> None:
        hunk = MergeHunk(
            kind=MergeHunkKind.OVERLAP, start_line=1, base_lines=["a\n"], team_lines=["b\n"], engine_lines=["c\n"]
        )

        assert hunk.kept_lines == ["b\n"]

    def test_an_engine_change_differs_from_the_base(self) -> None:
        changed = MergeHunk(kind=MergeHunkKind.MERGED, start_line=1, base_lines=["a\n"], engine_lines=["c\n"])
        unchanged = MergeHunk(kind=MergeHunkKind.MERGED, start_line=1, base_lines=["a\n"], engine_lines=["a\n"])

        assert changed.is_engine_change is True
        assert unchanged.is_engine_change is False
