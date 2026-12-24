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
from hscaffold.core.terminal.output.view.activity.activity import ActivityScreenView
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.activity.approval.approval import ActivityApprovalLine
from hscaffold.model.module.board.activity.person.person import ActivityPersonBlock
from hscaffold.model.module.board.activity.screen.screen import ActivityScreen
from hscaffold.model.module.board.activity.ticket.ticket import ActivityTicketLine
from hscaffold.model.module.board.activity.unknown.unknown import ActivityUnknownLine
from hscaffold.model.module.board.view.enums import BoardDataSource, PullRequestCell
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.ticket.approval.enums import ApprovalKind

TOOL = "GitHub Projects"
DAY_S = 86400
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
HEADER = f"Team PROJECT roadmap on {TOOL}, synced 2 min ago, 3 people, 5 claims"
NOTE = "  The account octo-cat is the account of no person of the team."
PLAIN_FULL = [
    HEADER,
    "ana  Ana Martin  lead, developer",
    "  running T6.10 Start rule across people  claimed 2 days  worktree ../p-tickets/T6.10",
    "  review T6.09 Claim a ticket  claimed 3 days  PR #212  checks: passed",
    "ben  Ben Roux  developer",
    "  running T6.11 Approvals by named people  claimed 1 day  worktree ../p-tickets/T6.11",
    "  idle T6.12 Work in progress  claimed 6 days  released in 1 day",
    "chi  Chi Okafor  release-manager",
    "  nothing claimed",
    "unknown (octo-cat)  T6.16 Shared board  claimed 2 h",
    NOTE,
    "",
    "waiting Waiting for an approval",
    "  plan  T6.13  by ana  who may approve: lead (ana)",
    "  push  T6.09  by ana  who may approve: lead, reviewer (ana, chi)",
    "",
    "Unclaimed, may start",
    "  T6.14  T6.15  Claim with: hscaffold claim take T6.14",
]
PLAIN_NARROW = [
    HEADER,
    "ana  Ana Martin  lead, developer",
    "  running T6.10 Start rule across people  claimed 2 days",
    "    worktree ../p-tickets/T6.10",
    "  review T6.09 Claim a ticket  claimed 3 days",
    "    PR #212  checks: passed",
    "ben  Ben Roux  developer",
    "  running T6.11 Approvals by named people  claimed 1 day",
    "    worktree ../p-tickets/T6.11",
    "  idle T6.12 Work in progress  claimed 6 days",
    "    released in 1 day",
    *PLAIN_FULL[7:],
]
RICH_BODY = [
    "ana  Ana Martin  lead, developer",
    "  🔄 Running T6.10 Start rule across people  claimed 2 days  worktree ../p-tickets/T6.10",
    "  👀 In review T6.09 Claim a ticket  claimed 3 days  PR #212  checks: passed",
    "ben  Ben Roux  developer",
    "  🔄 Running T6.11 Approvals by named people  claimed 1 day  worktree ../p-tickets/T6.11",
    "  ⚠️ Idle claim T6.12 Work in progress  claimed 6 days  released in 1 day",
    *PLAIN_FULL[7:12],
    "⏳ Waiting for an approval",
    *PLAIN_FULL[13:],
]


def a_ticket(
    roadmap_id: str,
    title: str,
    state: TicketState = TicketState.RUNNING,
    claim_age_s: Optional[int] = DAY_S,
    idle_left_s: Optional[int] = None,
    link: Optional[BoardLink] = None,
) -> ActivityTicketLine:
    return ActivityTicketLine(
        roadmap_id=roadmap_id,
        title=title,
        state=state,
        claim_age_s=claim_age_s,
        idle_left_s=idle_left_s,
        link=link if link else BoardLink(),
    )


def a_person(
    person_id: str, name: str, roles: List[str], tickets: Optional[List[ActivityTicketLine]] = None
) -> ActivityPersonBlock:
    return ActivityPersonBlock(person_id=person_id, name=name, roles=roles, tickets=tickets if tickets else [])


def a_screen(
    tool: Optional[str] = TOOL,
    source: BoardDataSource = BoardDataSource.CACHE,
    data_age_s: Optional[int] = 120,
    tool_unread: bool = False,
    people: Optional[List[ActivityPersonBlock]] = None,
    unknown: Optional[List[ActivityUnknownLine]] = None,
    approvals: Optional[List[ActivityApprovalLine]] = None,
    may_start: Optional[List[str]] = None,
    warnings: Optional[List[str]] = None,
) -> ActivityScreen:
    return ActivityScreen(
        project="PROJECT",
        tool=tool,
        source=source,
        data_age_s=data_age_s,
        tool_unread=tool_unread,
        host_unread=False,
        people=people if people else [],
        unknown=unknown if unknown else [],
        approvals=approvals if approvals else [],
        may_start=may_start if may_start else [],
        warnings=warnings if warnings else [],
    )


def one_ticket_screen(ticket: ActivityTicketLine) -> ActivityScreen:
    return a_screen(people=[a_person("ana", "Ana Martin", ["lead"], [ticket])])


def the_full_screen() -> ActivityScreen:
    ana = a_person(
        "ana",
        "Ana Martin",
        ["lead", "developer"],
        [
            a_ticket(
                "T6.10",
                "Start rule across people",
                claim_age_s=2 * DAY_S,
                link=BoardLink(worktree="../p-tickets/T6.10"),
            ),
            a_ticket(
                "T6.09",
                "Claim a ticket",
                TicketState.IN_REVIEW,
                claim_age_s=3 * DAY_S,
                link=BoardLink(cell=PullRequestCell.FOUND, pull_request=212, checks_failed=0),
            ),
        ],
    )
    ben = a_person(
        "ben",
        "Ben Roux",
        ["developer"],
        [
            a_ticket("T6.11", "Approvals by named people", link=BoardLink(worktree="../p-tickets/T6.11")),
            a_ticket("T6.12", "Work in progress", claim_age_s=6 * DAY_S, idle_left_s=DAY_S),
        ],
    )
    chi = a_person("chi", "Chi Okafor", ["release-manager"])
    return a_screen(
        people=[ana, ben, chi],
        unknown=[ActivityUnknownLine(account="octo-cat", ticket=a_ticket("T6.16", "Shared board", claim_age_s=7200))],
        approvals=[
            ActivityApprovalLine(kind=ApprovalKind.PLAN, ticket="T6.13", author="ana", roles=["lead"], people=["ana"]),
            ActivityApprovalLine(
                kind=ApprovalKind.PUSH,
                ticket="T6.09",
                author="ana",
                roles=["lead", "reviewer"],
                people=["ana", "chi"],
            ),
        ],
        may_start=["T6.14", "T6.15"],
    )


def plain_console(out: io.StringIO) -> TerminalConsole:
    return TerminalConsole(probe=ModeProbe(environment={}, stdout=out, stdin=io.StringIO(), plain=True))


def plain_output(screen: ActivityScreen) -> str:
    out = io.StringIO()
    ActivityScreenView(plain_console(out)).display(screen)
    return out.getvalue()


def terminal_output(
    monkeypatch: pytest.MonkeyPatch,
    screen: ActivityScreen,
    width_cols: int,
    extra: Optional[Dict[str, str]] = None,
) -> str:
    out = io.StringIO()
    stdin = io.StringIO()
    monkeypatch.setattr(out, "isatty", lambda: True)
    monkeypatch.setattr(stdin, "isatty", lambda: True)
    environment = {"TERM": "xterm-256color", "COLUMNS": str(width_cols), **(extra or {})}
    probe = ModeProbe(environment=environment, stdout=out, stdin=stdin)
    ActivityScreenView(TerminalConsole(probe=probe)).display(screen)
    return out.getvalue()


def lines_of(output: str) -> List[str]:
    return ANSI.sub("", output).splitlines()


def text_of(lines: List[str]) -> str:
    return "".join(f"{line}\n" for line in lines)
