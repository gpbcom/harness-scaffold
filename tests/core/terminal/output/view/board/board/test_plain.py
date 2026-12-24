from __future__ import annotations

import re
from typing import Optional

import pytest

from hscaffold.core.terminal.output.view.board.board import BoardScreenView
from hscaffold.model.module.board.view.enums import BoardDataSource
from hscaffold.model.module.board.view.screen.screen import BoardScreen
from tests.core.terminal.output.view.board.board.helpers import (
    PLAIN_FULL,
    TOOL,
    lines_of,
    plain_output,
    text_of,
    the_full_screen,
)


class TestPlainBoard:
    def test_the_full_screen_prints_the_exact_plain_snapshot(self) -> None:
        assert plain_output(the_full_screen()) == text_of(PLAIN_FULL)

    def test_plain_output_is_ascii_with_no_escape_and_no_carriage_return(self) -> None:
        written = plain_output(the_full_screen()).encode("utf-8")
        assert b"\x1b" not in written
        assert b"\r" not in written
        assert written.isascii()

    def test_each_ticket_has_one_line_that_starts_with_its_column_word(self) -> None:
        screen = the_full_screen()
        expected = [ticket.roadmap_id for phase in screen.phases for ticket in phase.tickets]
        lines = [line for line in lines_of(plain_output(screen)) if line.startswith("    ")]
        pattern = r"    (done|running|review|planned|ready|backlog) (T\d+\.\d\d) "
        matches = [re.match(pattern, line) for line in lines]
        assert all(matches)
        assert sorted(match.group(2) for match in matches if match) == sorted(expected)

    @pytest.mark.parametrize(
        ("source", "data_age_s", "freshness"),
        [
            (BoardDataSource.LIVE, None, "live"),
            (BoardDataSource.FILES, None, "from the files"),
            (BoardDataSource.CACHE, None, "cached"),
            (BoardDataSource.CACHE, 7200, "synced 2 h ago"),
        ],
    )
    def test_the_header_says_how_fresh_the_data_is(
        self, source: BoardDataSource, data_age_s: Optional[int], freshness: str
    ) -> None:
        screen = BoardScreen(project="PROJECT", tool=TOOL, source=source, data_age_s=data_age_s)
        header = lines_of(plain_output(screen))[0]
        assert header == f"board: PROJECT roadmap on {TOOL}, {freshness}, 0 running, 0 in review"

    @pytest.mark.parametrize(
        ("age_s", "text"),
        [
            (0, "0 s"),
            (59, "59 s"),
            (60, "1 min"),
            (3599, "59 min"),
            (3600, "1 h"),
            (86399, "23 h"),
            (86400, "1 day"),
            (172799, "1 day"),
            (172800, "2 days"),
        ],
    )
    def test_an_age_is_written_in_its_largest_whole_unit(self, age_s: int, text: str) -> None:
        assert BoardScreenView().age_text(age_s) == text

    def test_an_unread_tool_with_no_age_warns_without_one(self) -> None:
        source = BoardDataSource.CACHE
        screen = BoardScreen(project="PROJECT", tool=TOOL, source=source, tool_unread=True)
        lines = lines_of(plain_output(screen))
        assert f"[!] warning {TOOL} could not be read. Showing the cache." in lines
