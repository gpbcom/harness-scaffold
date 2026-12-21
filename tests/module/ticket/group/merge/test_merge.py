from __future__ import annotations

import pytest

from hscaffold.model.extension.pack.merge.enums import MergeKind
from hscaffold.model.extension.pack.merge.file.file import MergeableFile
from hscaffold.module.ticket.group.exception import SETicketGroupMergeConflict
from hscaffold.module.ticket.group.merge.merge import MergeableMerge

LIST_FILE = MergeableFile(pattern="pyproject.toml", kind=MergeKind.LIST)
GENERATED_FILE = MergeableFile(pattern="uv.lock", kind=MergeKind.GENERATED, command="uv lock")


class TestMergeableMerge:
    @pytest.mark.parametrize(
        ("base", "development", "ticket", "expected"),
        [
            pytest.param("a\nb\n", "a\ndev\nb\n", "a\ntick\nb\n", "a\ndev\ntick\nb\n", id="same-place"),
            pytest.param("a\nb\nc\n", "a\ndev\nb\nc\n", "a\nb\ntick\nc\n", "a\ndev\nb\ntick\nc\n", id="different"),
            pytest.param("a\nb\n", "a\nb\nsame\n", "a\nb\nsame\n", "a\nb\nsame\n", id="added-by-both-once"),
            pytest.param("a\nb\n", "a\nb\n", "a\nb\ntick\n", "a\nb\ntick\n", id="at-the-end"),
            pytest.param("a\nb\n", "a\nb\ndev\n", "a\nb\ntick\n", "a\nb\ndev\ntick\n", id="end-of-both"),
            pytest.param("a\nb\n", "a\nb\n", "a\nb\n", "a\nb\n", id="no-change"),
        ],
    )
    def test_a_list_keeps_the_lines_of_both_sides(
        self, base: str, development: str, ticket: str, expected: str
    ) -> None:
        assert MergeableMerge().merge(LIST_FILE, base, development, ticket) == expected

    @pytest.mark.parametrize(
        ("development", "ticket"),
        [
            pytest.param("a\n", "a\nb\n", id="development-removed"),
            pytest.param("a\nb\n", "a\n", id="ticket-removed"),
            pytest.param("a\nX\n", "a\nb\n", id="development-changed"),
            pytest.param("a\nb\n", "a\nX\n", id="ticket-changed"),
        ],
    )
    def test_a_removed_or_changed_base_line_is_a_conflict(self, development: str, ticket: str) -> None:
        with pytest.raises(SETicketGroupMergeConflict):
            MergeableMerge().merge(LIST_FILE, "a\nb\n", development, ticket)

    def test_the_conflict_names_the_file_pattern(self) -> None:
        with pytest.raises(SETicketGroupMergeConflict) as raised:
            MergeableMerge().merge(LIST_FILE, "a\nb\n", "a\n", "a\nb\n")
        assert "pyproject.toml" in str(raised.value)

    def test_a_generated_file_returns_the_development_text_unchanged(self) -> None:
        merged = MergeableMerge().merge(GENERATED_FILE, "base\n", "development\n", "ticket\n")
        assert merged == "development\n"
