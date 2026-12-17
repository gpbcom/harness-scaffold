from __future__ import annotations

import logging
from typing import List

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.engine.managed.merge.enums import MergeHunkKind
from hscaffold.model.engine.managed.merge.hunk.hunk import MergeHunk
from hscaffold.model.engine.managed.merge.merge import FileMerge
from hscaffold.module.lifecycle.upgrade.preview.preview import UpgradePreview
from tests.module.lifecycle.tty import TtyProbe


def an_engine_change(line: int) -> MergeHunk:
    return MergeHunk(
        kind=MergeHunkKind.MERGED,
        start_line=line,
        base_lines=["old\n"],
        team_lines=["old\n"],
        engine_lines=["new engine\n"],
    )


def a_team_change(line: int) -> MergeHunk:
    return MergeHunk(
        kind=MergeHunkKind.MERGED,
        start_line=line,
        base_lines=["old\n"],
        team_lines=["team secret\n"],
        engine_lines=["old\n"],
    )


def an_overlap(line: int) -> MergeHunk:
    return MergeHunk(
        kind=MergeHunkKind.OVERLAP,
        start_line=line,
        base_lines=["old\n"],
        team_lines=["team one\n", "team two\n"],
        engine_lines=["engine one\n"],
    )


def a_merge(path: str, hunks: List[MergeHunk]) -> FileMerge:
    return FileMerge(path=path, hunks=hunks)


def shown(merges: List[FileMerge]) -> str:
    probe = TtyProbe(interactive=False)
    UpgradePreview("upgrade", TerminalConsole(probe=probe)).display_merges(merges)
    return probe.output.getvalue()


class TestMergeBlock:
    def test_an_empty_sequence_prints_nothing(self) -> None:
        assert shown([]) == ""

    def test_an_engine_change_is_printed_and_a_team_only_hunk_is_not(self) -> None:
        text = shown([a_merge("a.md", [a_team_change(3), an_engine_change(20)])])
        assert UpgradePreview.MERGE_TITLE in text
        assert UpgradePreview.MERGED_LINE.format(path="a.md", line=20) in text
        assert text.count("merged  a.md") == 1
        assert "line 3" not in text

    def test_an_overlap_recommends_keeping_the_team_text(self) -> None:
        text = shown([a_merge("a.md", [an_overlap(12)])])
        assert UpgradePreview.OVERLAP_LINE.format(path="a.md", line=12) in text
        assert "keep your text (recommended)" in text

    def test_several_files_keep_their_order(self) -> None:
        text = shown(
            [
                a_merge("b.md", [an_engine_change(2)]),
                a_merge("a.md", [an_engine_change(5)]),
            ]
        )
        assert text.index("merged  b.md") < text.index("merged  a.md")

    def test_the_team_side_of_an_overlap_comes_before_the_engine_side(self) -> None:
        probe = TtyProbe(interactive=False)
        merge = a_merge("a.md", [an_overlap(12)])
        UpgradePreview("upgrade", TerminalConsole(probe=probe)).display_overlap(merge, merge.hunks[0])
        text = probe.output.getvalue()
        team = text.index(UpgradePreview.TEAM_SIDE.format(line=12))
        engine = text.index(UpgradePreview.ENGINE_SIDE.format(line=12))
        assert team < text.index("team one") < text.index("team two") < engine
        assert engine < text.index("engine one")

    @pytest.mark.parametrize("lines", [[4], [4, 9, 30]])
    def test_an_unmerged_file_prints_one_line_per_engine_change(self, lines: List[int]) -> None:
        probe = TtyProbe(interactive=False)
        merge = a_merge("a.md", [an_engine_change(line) for line in lines] + [a_team_change(1)])
        UpgradePreview("upgrade", TerminalConsole(probe=probe)).display_unmerged(merge)
        text = probe.output.getvalue()
        assert text.count("unmerged  a.md") == len(lines)
        for line in lines:
            assert UpgradePreview.UNMERGED_LINE.format(path="a.md", line=line) in text

    def test_no_content_of_a_line_appears_in_the_logs(self, caplog: pytest.LogCaptureFixture) -> None:
        merge = a_merge("a.md", [a_team_change(3), an_engine_change(20), an_overlap(12)])
        with caplog.at_level(logging.DEBUG):
            screen = UpgradePreview("upgrade", TerminalConsole(probe=TtyProbe(interactive=False)))
            screen.display_merges([merge])
            screen.display_overlap(merge, merge.hunks[1])
            screen.display_unmerged(merge)
        for content in ("team secret", "new engine", "team one", "engine one"):
            assert content not in caplog.text
