from __future__ import annotations

import io
from typing import Optional

import pytest

from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.activity.activity import ActivityScreenView
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.activity.approval.approval import ActivityApprovalLine
from hscaffold.model.module.board.activity.unknown.unknown import ActivityUnknownLine
from hscaffold.model.module.board.view.enums import BoardDataSource, PullRequestCell
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from tests.core.terminal.output.view.activity.activity.helpers import (
    NOTE,
    TOOL,
    a_person,
    a_screen,
    a_ticket,
    lines_of,
    one_ticket_screen,
    plain_console,
    plain_output,
    the_full_screen,
)


class TestPlainActivity:
    def test_plain_output_is_ascii_with_no_escape_and_no_carriage_return(self) -> None:
        written = plain_output(the_full_screen()).encode("utf-8")
        assert b"\x1b" not in written
        assert b"\r" not in written
        assert written.isascii()

    @pytest.mark.parametrize("word", ["running", "review", "idle", "waiting"])
    def test_each_state_is_said_with_its_word(self, word: str) -> None:
        lines = lines_of(plain_output(the_full_screen()))
        assert any(line.lstrip().startswith(f"{word} ") for line in lines)

    def test_a_screen_with_no_claim_says_how_to_claim_one_after_the_people(self) -> None:
        screen = a_screen(people=[a_person("chi", "Chi Okafor", ["release-manager"])])
        lines = lines_of(plain_output(screen))
        assert lines[0].endswith("1 people, 0 claims")
        assert lines[1:] == [
            "chi  Chi Okafor  release-manager",
            "  nothing claimed",
            ActivityScreenView.EMPTY_LINE,
        ]

    def test_an_unknown_account_is_named_and_explained(self) -> None:
        lines = lines_of(plain_output(the_full_screen()))
        first = lines.index("unknown (octo-cat)  T6.16 Shared board  claimed 2 h")
        assert lines[first + 1] == NOTE

    @pytest.mark.parametrize(
        ("link", "cells"),
        [
            (BoardLink(cell=PullRequestCell.UNKNOWN, worktree="../p-tickets/T6.01"), "  PR ?"),
            (BoardLink(cell=PullRequestCell.PLAIN_GIT, branch="feature/T6.01"), "  branch feature/T6.01"),
            (
                BoardLink(cell=PullRequestCell.FOUND, pull_request=7, checks_failed=2),
                "  PR #7  checks: 2 failed",
            ),
            (BoardLink(), ""),
        ],
    )
    def test_the_link_cell_says_what_is_known(self, link: BoardLink, cells: str) -> None:
        screen = one_ticket_screen(a_ticket("T6.01", "Board model", link=link))
        lines = lines_of(plain_output(screen))
        assert f"  running T6.01 Board model  claimed 1 day{cells}" in lines

    def test_an_idle_ticket_puts_the_release_before_its_link(self) -> None:
        ticket = a_ticket("T6.01", "Board model", idle_left_s=7200, link=BoardLink(worktree="../w"))
        lines = lines_of(plain_output(one_ticket_screen(ticket)))
        assert "  idle T6.01 Board model  claimed 1 day  released in 2 h  worktree ../w" in lines

    def test_a_claim_with_no_age_says_a_question_mark(self) -> None:
        ticket = a_ticket("T6.01", "Board model", TicketState.IN_REVIEW, claim_age_s=None)
        lines = lines_of(plain_output(one_ticket_screen(ticket)))
        assert "  review T6.01 Board model  claimed ?" in lines

    @pytest.mark.parametrize(
        ("tool", "source", "data_age_s", "freshness"),
        [
            (TOOL, BoardDataSource.LIVE, None, f"{TOOL}, live"),
            (None, BoardDataSource.FILES, None, "no tool, from the files"),
            (TOOL, BoardDataSource.CACHE, None, f"{TOOL}, cached"),
            (TOOL, BoardDataSource.CACHE, 7200, f"{TOOL}, synced 2 h ago"),
        ],
    )
    def test_the_header_names_the_tool_and_the_freshness(
        self, tool: Optional[str], source: BoardDataSource, data_age_s: Optional[int], freshness: str
    ) -> None:
        screen = a_screen(tool=tool, source=source, data_age_s=data_age_s)
        header = lines_of(plain_output(screen))[0]
        assert header == f"Team PROJECT roadmap on {freshness}, 0 people, 0 claims"

    @pytest.mark.parametrize(
        ("data_age_s", "warning"),
        [
            (172800, f"{TOOL} could not be read. Showing the cache, 2 days old."),
            (None, f"{TOOL} could not be read. Showing the cache."),
        ],
    )
    def test_an_unread_tool_is_warned_about_after_the_header(self, data_age_s: Optional[int], warning: str) -> None:
        screen = a_screen(tool_unread=True, data_age_s=data_age_s, warnings=["The host could not be read."])
        lines = lines_of(plain_output(screen))
        assert lines[1:3] == [f"[!] warning {warning}", "[!] warning The host could not be read."]

    def test_an_approval_with_no_author_and_no_holder_says_so(self) -> None:
        line = ActivityApprovalLine(kind=ApprovalKind.PLAN, ticket="T6.13", roles=["lead"])
        lines = lines_of(plain_output(a_screen(approvals=[line])))
        assert "  plan  T6.13  by ?  who may approve: lead (nobody)" in lines

    def test_nothing_waiting_and_nothing_to_start_print_no_group(self) -> None:
        ticket = a_ticket("T6.01", "Board model")
        written = plain_output(one_ticket_screen(ticket))
        assert "Waiting for an approval" not in written
        assert "Unclaimed, may start" not in written
        assert "" not in lines_of(written)

    def test_an_unknown_line_counts_as_a_claim(self) -> None:
        unknown = ActivityUnknownLine(account="octo-cat", ticket=a_ticket("T6.16", "Shared board"))
        lines = lines_of(plain_output(a_screen(unknown=[unknown])))
        assert lines[0].endswith("0 people, 1 claims")
        assert ActivityScreenView.EMPTY_LINE not in lines

    def test_no_team_says_how_to_add_people(self) -> None:
        out = io.StringIO()
        console = plain_console(out)
        ActivityScreenView(console).no_team()
        badge = console.theme.badge(LineKind.INFORMATION, True)
        assert out.getvalue() == f"{badge} {ActivityScreenView.NO_TEAM_LINE}\n"
