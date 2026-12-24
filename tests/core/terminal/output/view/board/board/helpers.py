from __future__ import annotations

# Standard library imports
import io
import re
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.output.view.board.board import BoardScreenView
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.enums import BoardDataSource, PullRequestCell
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.board.view.screen.screen import BoardScreen
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine

TOOL = "GitHub Projects"
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
RULE = "-" * 80
ADVICE = [
    "Ready now: T6.05. Plan with: hscaffold ticket plan T6.05",
    "In review, checks failed: T5.11, PR #212",
    "Merged, worktree still there: 2. Free them with: hscaffold board prune",
]
PLAIN_FULL = [
    "board: PROJECT roadmap on GitHub Projects, synced 2 min ago, 2 running, 1 in review",
    RULE,
    "",
    "P5 Orchestrator and tickets [done 2/4]",
    "  done (2)",
    "    done T5.01 Task graph",
    "    done T5.02 Wave runner",
    "  running (1)",
    "    running T5.10 Progress reports, ana, worktree ../p-tickets/T5.10",
    "  review (1)",
    "    review T5.11 Resume a stopped run, ben, PR #212, checks: 1 failed",
    "",
    "P6 Board, GitFlow and release [done 2/7]",
    "  done (2)",
    "    done T6.01 Board model",
    "    done T6.02 Card moves",
    "  running (1)",
    "    running T6.03 Board in the terminal, ana, worktree ../p-tickets/T6.03",
    "  planned (1)",
    "    planned T6.04 Publish with automerge, ben",
    "  ready (2)",
    "    ready T6.05 Branch verdicts",
    "    ready T6.06 Release notes",
    "  backlog (1)",
    "    backlog T6.07 Release workflow, waits for T6.06",
    "",
    f"[next] next step {ADVICE[0]}",
    f"[next] next step {ADVICE[1]}",
    f"[next] next step {ADVICE[2]}",
]
RICH_PHASES = [
    "",
    "P5 Orchestrator and tickets [done 2/4]",
    "  🏁 Done (2)  T5.01  T5.02",
    "  🔄 Running (1)",
    "    T5.10 Progress reports, ana, worktree ../p-tickets/T5.10",
    "  👀 In review (1)",
    "    T5.11 Resume a stopped run, ben, PR #212, checks: 1 failed",
    "",
    "P6 Board, GitFlow and release [done 2/7]",
    "  🏁 Done (2)  T6.01  T6.02",
    "  🔄 Running (1)",
    "    T6.03 Board in the terminal, ana, worktree ../p-tickets/T6.03",
    "  📋 Planned (1)",
    "    T6.04 Publish with automerge, ben",
    "  🟢 Ready (2)  T6.05  T6.06",
    "  📥 Backlog (1)  T6.07 waits for T6.06",
]
RICH_FULL = [
    "🗂️ board: PROJECT roadmap on GitHub Projects, synced 2 min ago, 2 running, 1 in review",
    "─" * 80,
    *RICH_PHASES,
    "",
    f"💡 next step {ADVICE[0]}",
    f"💡 next step {ADVICE[1]}",
    f"💡 next step {ADVICE[2]}",
]


def a_ticket(
    roadmap_id: str,
    title: str,
    state: TicketState,
    assignee: Optional[str] = None,
    link: Optional[BoardLink] = None,
    blocked_by: Optional[List[str]] = None,
) -> BoardTicketLine:
    return BoardTicketLine(
        roadmap_id=roadmap_id,
        title=title,
        state=state,
        assignee=assignee,
        link=link if link else BoardLink(),
        blocked_by=blocked_by if blocked_by else [],
    )


def a_phase(tickets: List[BoardTicketLine]) -> BoardPhaseBlock:
    return BoardPhaseBlock(roadmap_id="P6", title="Board, GitFlow and release", tickets=tickets)


def the_full_screen() -> BoardScreen:
    first = BoardPhaseBlock(
        roadmap_id="P5",
        title="Orchestrator and tickets",
        tickets=[
            a_ticket("T5.01", "Task graph", TicketState.DONE),
            a_ticket("T5.02", "Wave runner", TicketState.DONE),
            a_ticket(
                "T5.10",
                "Progress reports",
                TicketState.RUNNING,
                "ana",
                BoardLink(worktree="../p-tickets/T5.10"),
            ),
            a_ticket(
                "T5.11",
                "Resume a stopped run",
                TicketState.IN_REVIEW,
                "ben",
                BoardLink(cell=PullRequestCell.FOUND, pull_request=212, checks_failed=1),
            ),
        ],
    )
    second = a_phase(
        [
            a_ticket("T6.01", "Board model", TicketState.DONE),
            a_ticket("T6.02", "Card moves", TicketState.DONE),
            a_ticket(
                "T6.03",
                "Board in the terminal",
                TicketState.RUNNING,
                "ana",
                BoardLink(worktree="../p-tickets/T6.03"),
            ),
            a_ticket("T6.04", "Publish with automerge", TicketState.PLANNED, "ben"),
            a_ticket("T6.05", "Branch verdicts", TicketState.READY),
            a_ticket("T6.06", "Release notes", TicketState.READY),
            a_ticket("T6.07", "Release workflow", TicketState.BACKLOG, blocked_by=["T6.06"]),
        ]
    )
    return BoardScreen(
        project="PROJECT",
        tool=TOOL,
        source=BoardDataSource.CACHE,
        data_age_s=120,
        phases=[first, second],
        advice=ADVICE,
    )


def plain_output(screen: BoardScreen) -> str:
    out = io.StringIO()
    probe = ModeProbe(environment={}, stdout=out, stdin=io.StringIO(), plain=True)
    BoardScreenView(TerminalConsole(probe=probe)).display(screen)
    return out.getvalue()


def terminal_output(
    monkeypatch: pytest.MonkeyPatch,
    screen: BoardScreen,
    width_cols: int,
    extra: Optional[Dict[str, str]] = None,
) -> str:
    out = io.StringIO()
    stdin = io.StringIO()
    monkeypatch.setattr(out, "isatty", lambda: True)
    monkeypatch.setattr(stdin, "isatty", lambda: True)
    environment = {"TERM": "xterm-256color", "COLUMNS": str(width_cols), **(extra or {})}
    probe = ModeProbe(environment=environment, stdout=out, stdin=stdin)
    BoardScreenView(TerminalConsole(probe=probe)).display(screen)
    return out.getvalue()


def lines_of(output: str) -> List[str]:
    return ANSI.sub("", output).splitlines()


def text_of(lines: List[str]) -> str:
    return "".join(f"{line}\n" for line in lines)
