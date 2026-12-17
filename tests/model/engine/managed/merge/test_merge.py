from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.merge.enums import MergeHunkKind
from hscaffold.model.engine.managed.merge.exception import (
    SEFileMergeInvalidBaseText,
    SEFileMergeInvalidEngineText,
    SEFileMergeInvalidHunks,
    SEFileMergeInvalidPath,
    SEFileMergeInvalidTeamText,
    SEInvalidFileMergeException,
)
from hscaffold.model.engine.managed.merge.hunk.hunk import MergeHunk
from hscaffold.model.engine.managed.merge.merge import FileMerge


class TestFileMerge:
    @staticmethod
    def _hunk(kind: MergeHunkKind, start_line: int, base: str = "a\n", engine: str = "a\n") -> MergeHunk:
        return MergeHunk(kind=kind, start_line=start_line, base_lines=[base], team_lines=["t\n"], engine_lines=[engine])

    def test_defaults(self) -> None:
        merge = FileMerge(path="a/b.md")

        assert merge.base_text == ""
        assert merge.team_text == ""
        assert merge.engine_text == ""
        assert merge.hunks == []
        assert FileMerge.model_fields["path"].is_required()

    def test_full_valid_construction(self) -> None:
        hunk = self._hunk(MergeHunkKind.MERGED, 1)
        merge = FileMerge(path="a/b.md", base_text="a\n", team_text="t\n", engine_text="e\n", hunks=[hunk])

        assert merge.path == "a/b.md"
        assert merge.base_text == "a\n"
        assert merge.team_text == "t\n"
        assert merge.engine_text == "e\n"
        assert merge.hunks == [hunk]

    def test_none_becomes_the_default(self) -> None:
        merge = FileMerge.model_validate(
            {"path": "a", "base_text": None, "team_text": None, "engine_text": None, "hunks": None}
        )

        assert merge.base_text == ""
        assert merge.team_text == ""
        assert merge.engine_text == ""
        assert merge.hunks == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "", SEFileMergeInvalidPath),
            ("path", "   ", SEFileMergeInvalidPath),
            ("path", 5, SEFileMergeInvalidPath),
            ("path", None, SEFileMergeInvalidPath),
            ("path", True, SEFileMergeInvalidPath),
            ("path", "../x", SEFileMergeInvalidPath),
            ("path", "a/../x", SEFileMergeInvalidPath),
            ("path", "/etc/x", SEFileMergeInvalidPath),
            ("path", "C:/x", SEFileMergeInvalidPath),
            ("base_text", 5, SEFileMergeInvalidBaseText),
            ("base_text", ["a"], SEFileMergeInvalidBaseText),
            ("team_text", 5, SEFileMergeInvalidTeamText),
            ("team_text", ["a"], SEFileMergeInvalidTeamText),
            ("engine_text", 5, SEFileMergeInvalidEngineText),
            ("engine_text", ["a"], SEFileMergeInvalidEngineText),
            ("hunks", "x", SEFileMergeInvalidHunks),
            ("hunks", 5, SEFileMergeInvalidHunks),
            ("hunks", [5], SEFileMergeInvalidHunks),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"path": "a"}
        data[field] = value

        with pytest.raises(exception):
            FileMerge.model_validate(data)

    @pytest.mark.parametrize("path", ["../x", "/etc/x", "C:/x", "C:\\x", "a\\..\\x"])
    def test_an_escaping_path_is_refused(self, path: str) -> None:
        with pytest.raises(SEFileMergeInvalidPath):
            FileMerge(path=path)

    def test_a_backslash_is_read_as_a_slash(self) -> None:
        assert FileMerge(path="  a\\b.md ").path == "a/b.md"

    @pytest.mark.parametrize(
        "exception",
        [
            SEFileMergeInvalidBaseText,
            SEFileMergeInvalidEngineText,
            SEFileMergeInvalidHunks,
            SEFileMergeInvalidPath,
            SEFileMergeInvalidTeamText,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidFileMergeException)
        assert issubclass(SEInvalidFileMergeException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FileMerge.model_validate({"path": "a", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        merge = FileMerge(path="a")

        with pytest.raises(ValidationError):
            merge.path = "b"

    def test_round_trip(self) -> None:
        merge = FileMerge(
            path="a/b.md",
            base_text="a\n",
            team_text="t\n",
            engine_text="e\n",
            hunks=[self._hunk(MergeHunkKind.MERGED, 1), self._hunk(MergeHunkKind.OVERLAP, 3)],
        )

        assert FileMerge.model_validate(merge.model_dump()) == merge
        assert FileMerge.model_validate_json(merge.model_dump_json()) == merge

    def test_hunks_given_out_of_order_come_back_sorted_by_start_line(self) -> None:
        merge = FileMerge(
            path="a",
            hunks=[
                self._hunk(MergeHunkKind.MERGED, 5),
                self._hunk(MergeHunkKind.OVERLAP, 1),
                self._hunk(MergeHunkKind.MERGED, 3),
            ],
        )

        assert [hunk.start_line for hunk in merge.hunks] == [1, 3, 5]

    def test_a_dict_hunk_is_validated(self) -> None:
        merge = FileMerge.model_validate({"path": "a", "hunks": [{"kind": "overlap", "start_line": 2}]})

        assert merge.hunks == [MergeHunk(kind=MergeHunkKind.OVERLAP, start_line=2)]

    def test_an_invalid_dict_hunk_is_refused(self) -> None:
        with pytest.raises(SEFileMergeInvalidHunks):
            FileMerge.model_validate({"path": "a", "hunks": [{"kind": "overlap", "start_line": 0}]})

    def test_merged_hunks_and_overlaps_are_split_by_kind_in_order(self) -> None:
        merged_one = self._hunk(MergeHunkKind.MERGED, 1)
        overlap = self._hunk(MergeHunkKind.OVERLAP, 2)
        merged_two = self._hunk(MergeHunkKind.MERGED, 3)
        merge = FileMerge(path="a", hunks=[merged_two, overlap, merged_one])

        assert merge.merged_hunks == [merged_one, merged_two]
        assert merge.overlaps == [overlap]

    @pytest.mark.parametrize(
        ("kinds", "expected"),
        [
            ([], False),
            ([MergeHunkKind.MERGED], False),
            ([MergeHunkKind.MERGED, MergeHunkKind.OVERLAP], True),
        ],
    )
    def test_has_overlap_tells_whether_a_hunk_overlaps(self, kinds: List[MergeHunkKind], expected: bool) -> None:
        merge = FileMerge(path="a", hunks=[self._hunk(kind, index + 1) for index, kind in enumerate(kinds)])

        assert merge.has_overlap is expected

    def test_engine_changes_are_the_hunks_the_engine_changed(self) -> None:
        changed = self._hunk(MergeHunkKind.MERGED, 1, engine="c\n")
        unchanged = self._hunk(MergeHunkKind.MERGED, 2)
        overlap = self._hunk(MergeHunkKind.OVERLAP, 3, engine="d\n")
        merge = FileMerge(path="a", hunks=[overlap, unchanged, changed])

        assert merge.engine_changes == [changed, overlap]
