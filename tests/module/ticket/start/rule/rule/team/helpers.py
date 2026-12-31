from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, NamedTuple, Optional, Sequence

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.ticket.start.rule.rule import StartRule
from hscaffold.module.ticket.start.rule.team.team import StartTeam
from tests.module.ticket.run.helpers import a_limit, git
from tests.module.ticket.start.rule.rule.helpers import (
    OTHER,
    TICKET,
    a_repository,
    a_row,
    commit,
    judge,
    write_plan,
)
from tests.module.ticket.start.rule.team.stand_in_host import StandInGitHost
from tests.module.ticket.start.rule.team.stand_in_tool import StandInBoardTool

ANA = "Ana"
BOB = "Bob"
OWN_ITEM = "101"
OTHER_ITEM = "102"
OTHER_HOLDER = StartTeam.TICKET_HOLDER.format(ticket=OTHER, person=ANA)


class TwoClones(NamedTuple):
    """Two people, each in a clone of one bare remote, sharing one board and one Git host."""

    ana: Path
    bob: Path
    tool: StandInBoardTool
    host: StandInGitHost


def a_team_config(
    tool: str = "github-projects", languages: Optional[List[str]] = None, team: bool = True
) -> HarnessConfig:
    """Build a configuration with a project-management tool and, unless told otherwise, a team section."""
    document = {
        "project": {"name": "demo"},
        "languages": list(languages) if languages is not None else [],
        "git": {"host": "github"},
        "project-management": {"tool": tool},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
        "modules": {"tickets": True},
    }
    if team:
        document["team"] = {
            "people": [
                {"id": "ana", "name": ANA, "git-account": "ana", "roles": ["developer"]},
                {"id": "bob", "name": BOB, "git-account": "bob", "roles": ["developer"]},
            ],
            "roles": [{"name": "developer"}],
            "approvers": {"plan": ["developer"], "push": ["developer"], "release": ["developer"]},
        }
    return HarnessConfig.model_validate(document)


def an_item(ticket: str, tool_id: str, person: str, column: TicketState = TicketState.RUNNING) -> BoardItem:
    """Build the board item of a ticket, held by a person whose account id is an email."""
    return BoardItem(
        roadmap_id=ticket,
        kind=BoardItemKind.TICKET,
        title=f"Ticket {ticket}",
        tool_id=tool_id,
        column=column,
        assignee=ToolAccount(id=f"{person.lower()}@example.test", display_name=person),
    )


def two_clones(folder: Path) -> TwoClones:
    """Build a bare remote with Ana's and Bob's clones, and a board holding one ticket of each."""
    seed = a_repository(folder / "seed")
    remote = folder / "remote.git"
    git(folder, "clone", "-q", "--bare", str(seed), str(remote))
    for name in ("ana", "bob"):
        git(folder, "clone", "-q", str(remote), str(folder / name))
    tool = StandInBoardTool()
    tool.items = [
        an_item(TICKET, OWN_ITEM, BOB, TicketState.PLANNED),
        an_item(OTHER, OTHER_ITEM, ANA),
    ]
    return TwoClones(folder / "ana", folder / "bob", tool, StandInGitHost())


def a_team_rule(root: Path, clones: TwoClones, config: Optional[HarnessConfig] = None) -> StartRule:
    """Build the rule of one clone, its team condition reading the shared board and host."""
    config = config if config is not None else a_team_config()
    team = StartTeam(root, config, host=clones.host, tool=clones.tool)
    return StartRule(root, config, limit=a_limit(), team=team)


def a_row_in(area: str, ticket: str = TICKET, prerequisites: Optional[List[str]] = None) -> RoadmapTicketRow:
    """Build a roadmap row whose ``where`` names one area."""
    return a_row(ticket, prerequisites).model_copy(update={"where": f"In `{area}`."})


def publish_of_ana(clones: TwoClones, files: Sequence[str], area: Optional[str] = None) -> None:
    """Start Ana's ticket from Ana's clone, which publishes its areas and plan files."""
    write_plan(clones.ana, OTHER, files)
    row = a_row_in(area, OTHER) if area is not None else a_row(OTHER)
    verdict = judge(a_team_rule(clones.ana, clones), row)
    assert verdict.state == StartState.READY, verdict.reasons


def publish_paths_of_ana(clones: TwoClones, paths: Sequence[str]) -> None:
    """Publish the given paths, as written, on the item of Ana's ticket."""
    team = StartTeam(clones.ana, a_team_config(), host=clones.host, tool=clones.tool)
    assert asyncio.run(team.read(OTHER)) == []
    assert asyncio.run(team.publish(OTHER, paths)) is None


def merge_on_remote(clone: Path, ticket: str) -> None:
    """Merge a ticket on the development branch of the remote."""
    commit(clone, f"{ticket}: merge feature/{ticket} into develop")
    git(clone, "push", "-q", "origin", "develop")


def open_pull(clones: TwoClones, files: Sequence[str], number: int = 7, ticket: str = OTHER) -> None:
    """Push a branch of Ana changing the files, and show its open pull request on the host."""
    branch = f"feature/{ticket}"
    git(clones.ana, "checkout", "-q", "-b", branch)
    for name in files:
        target = clones.ana / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("changed\n", encoding="utf-8")
    git(clones.ana, "add", "--", *files)
    commit(clones.ana, f"Work on {ticket}")
    git(clones.ana, "push", "-q", "origin", branch)
    git(clones.ana, "checkout", "-q", "develop")
    clones.host.pull_requests.append(
        PullRequest(number=number, address=f"https://example.test/pr/{number}", head=branch, base="develop")
    )
