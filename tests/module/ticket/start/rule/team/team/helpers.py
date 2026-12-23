from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional, Sequence

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.module.ticket.start.rule.team.change.change import PullRequestChanges
from hscaffold.module.ticket.start.rule.team.publication.publication import StartPublication
from hscaffold.module.ticket.start.rule.team.team import StartTeam
from tests.module.ticket.run.helpers import a_config, git
from tests.module.ticket.start.rule.team.stand_in_host import StandInGitHost
from tests.module.ticket.start.rule.team.stand_in_tool import StandInBoardTool

TICKET = "T1.01"
OTHER = "T1.02"
THIRD = "T1.03"
ANA = ToolAccount(id="ana", display_name="Ana")
BEN = ToolAccount(id="ben", display_name="Ben")
LOGGER = "hscaffold.module.ticket.start.rule.team.team"


def a_team_config(tool: ProjectManagementTool = ProjectManagementTool.GITHUB_PROJECTS) -> HarnessConfig:
    """Build the configuration of a team with the given project-management tool."""
    config = a_config()
    management = config.project_management.model_copy(update={"tool": tool})
    return config.model_copy(update={"project_management": management})


def an_item(
    ticket: str,
    assignee: Optional[ToolAccount],
    column: Optional[TicketState] = TicketState.RUNNING,
    closed: bool = False,
    tool_id: Optional[str] = "",
) -> BoardItem:
    """Build a board item, its tool id being ``item-<ticket>`` unless given."""
    return BoardItem(
        roadmap_id=ticket,
        kind=BoardItemKind.TICKET,
        title=f"{ticket} A ticket",
        tool_id=f"item-{ticket}" if tool_id == "" else tool_id,
        column=column,
        closed=closed,
        assignee=assignee,
    )


def a_record(ticket: str, paths: Sequence[str]) -> str:
    """Build the comment that publishes the paths of a ticket."""
    return StartPublication().body(ticket, paths)


def a_board(records: Dict[str, List[str]], items: Sequence[BoardItem]) -> StandInBoardTool:
    """Build a tool holding the items, each ticket of ``records`` having published its paths."""
    tool = StandInBoardTool()
    tool.items = list(items)
    tool.item_comments = {f"item-{ticket}": [a_record(ticket, paths)] for ticket, paths in records.items()}
    return tool


def a_shared_board() -> StandInBoardTool:
    """Build the board where Ben starts the ticket and Ana runs another one on ``src/a.py``."""
    return a_board({OTHER: ["src/a.py"]}, [an_item(TICKET, BEN), an_item(OTHER, ANA)])


def a_pull(number: int, head: str, address: str = "https://example.test/pr") -> PullRequest:
    """Build an open pull request from ``head`` into ``develop``."""
    return PullRequest(number=number, address=f"{address}/{number}", head=head, base="develop")


def a_host(*pull_requests: PullRequest) -> StandInGitHost:
    """Build a host listing the pull requests."""
    host = StandInGitHost()
    host.pull_requests = list(pull_requests)
    return host


def a_clone(tmp_path: Path, branches: Dict[str, List[str]]) -> Path:
    """Build a bare remote and a clone of it, each branch of ``branches`` pushed with its new files."""
    remote = tmp_path / "remote.git"
    clone = tmp_path / "clone"
    git(tmp_path, "init", "-q", "--bare", "-b", "develop", str(remote))
    git(tmp_path, "clone", "-q", str(remote), str(clone))
    git(clone, "config", "user.name", "Test")
    git(clone, "config", "user.email", "test@example.com")
    git(clone, "checkout", "-q", "-b", "develop")
    git(clone, "commit", "-q", "--allow-empty", "-m", "start")
    git(clone, "push", "-q", "origin", "develop")
    for branch, files in branches.items():
        git(clone, "checkout", "-q", "-b", branch, "develop")
        for name in files:
            path = clone / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"{branch}\n", encoding="utf-8")
        git(clone, "add", "--all")
        git(clone, "commit", "-q", "-m", branch)
        git(clone, "push", "-q", "origin", branch)
        git(clone, "checkout", "-q", "develop")
    return clone


def a_team(
    root: Path,
    tool: Optional[StandInBoardTool],
    host: StandInGitHost,
    config: Optional[HarnessConfig] = None,
) -> StartTeam:
    """Build the team condition over ``root`` with the stand-ins and real Git reads."""
    return StartTeam(
        root,
        config if config is not None else a_team_config(),
        host=host,
        tool=tool,
        changes=PullRequestChanges(root),
    )
