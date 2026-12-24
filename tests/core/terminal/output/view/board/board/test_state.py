from __future__ import annotations

from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.enums import BoardDataSource, PullRequestCell
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.board.view.screen.screen import BoardScreen
from tests.core.terminal.output.view.board.board.helpers import (
    ADVICE,
    RULE,
    TOOL,
    a_phase,
    a_ticket,
    lines_of,
    plain_output,
    the_full_screen,
)


class TestBoardStates:
    def test_an_empty_roadmap_says_how_to_add_a_phase(self) -> None:
        screen = BoardScreen(project="PROJECT", tool=TOOL)
        assert lines_of(plain_output(screen)) == [
            f"board: PROJECT roadmap on {TOOL}, from the files, 0 running, 0 in review",
            RULE,
            "[i] information The roadmap has no phase page yet. "
            "Add one under the roadmap folder, then run hscaffold board create.",
        ]

    def test_a_partial_screen_warns_and_shows_unknown_pull_requests(self) -> None:
        link = BoardLink(cell=PullRequestCell.UNKNOWN, worktree="../p-tickets/T5.11")
        ticket = a_ticket("T5.11", "Resume a stopped run", TicketState.IN_REVIEW, "ben", link)
        phase = BoardPhaseBlock(
            roadmap_id="P5",
            title="Orchestrator and tickets",
            tickets=[ticket],
        )
        screen = BoardScreen(
            project="PROJECT",
            tool=TOOL,
            source=BoardDataSource.CACHE,
            data_age_s=172800,
            tool_unread=True,
            phases=[phase],
            warnings=["The pull requests could not be read from github."],
        )
        assert lines_of(plain_output(screen)) == [
            f"board: PROJECT roadmap on {TOOL}, synced 2 days ago, 0 running, 1 in review",
            RULE,
            f"[!] warning {TOOL} could not be read. Showing the cache, 2 days old.",
            "[!] warning The pull requests could not be read from github.",
            "",
            "P5 Orchestrator and tickets [done 0/1]",
            "  review (1)",
            "    review T5.11 Resume a stopped run, ben, PR unknown, worktree ../p-tickets/T5.11",
        ]

    def test_a_done_screen_ends_with_at_most_three_next_steps(self) -> None:
        lines = lines_of(plain_output(the_full_screen()))
        assert lines[-4:] == ["", *(f"[next] next step {line}" for line in ADVICE)]
        assert not [line for line in lines if line.startswith("[!]")]

    def test_no_tool_says_the_columns_come_from_the_files(self) -> None:
        ticket = a_ticket("T6.05", "Branch verdicts", TicketState.READY)
        screen = BoardScreen(project="PROJECT", phases=[a_phase([ticket])])
        notice = "No project-management tool is configured. Columns are computed from the files."
        assert lines_of(plain_output(screen)) == [
            "board: PROJECT roadmap on no tool, from the files, 0 running, 0 in review",
            RULE,
            f"[i] information {notice}",
            "",
            "P6 Board, GitFlow and release [done 0/1]",
            "  ready (1)",
            "    ready T6.05 Branch verdicts",
        ]

    def test_plain_git_shows_the_branch_and_no_pull_request(self) -> None:
        link = BoardLink(cell=PullRequestCell.PLAIN_GIT, branch="feature/x")
        ticket = a_ticket("T6.03", "Board in the terminal", TicketState.RUNNING, "ana", link)
        screen = BoardScreen(project="PROJECT", tool=TOOL, phases=[a_phase([ticket])])
        lines = lines_of(plain_output(screen))
        cell = "PR none (plain Git), branch feature/x"
        assert f"    running T6.03 Board in the terminal, ana, {cell}" in lines
