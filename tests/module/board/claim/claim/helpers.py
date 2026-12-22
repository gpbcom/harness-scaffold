from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Optional, Tuple

# First-party imports
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.file.file import BoardFile
from tests.module.board.claim.stand_in_tool import StandInTool

HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: plain
project-management:
  tool: jira
  site: https://demo.atlassian.net
  project: DEMO
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
  specs: true
  board: true
team:
  people:
  - {id: ana, name: Ana Martin, git-account: ana-git, pm-account: ana-pm, roles: [developer]}
  - {id: ben, name: Ben Stone, git-account: ben-git, pm-account: ben-pm, roles: [developer]}
  - {id: lea, name: Lea Fox, git-account: lea-git, pm-account: lea-pm, roles: [lead]}
  - {id: old, name: Old Hand, git-account: old-git, pm-account: old-pm, roles: [developer], active: false}
  roles:
  - {name: developer, take-over: false}
  - {name: lead, take-over: true}
  approvers:
    plan: [lead]
    push: [lead]
    release: [lead]
"""
TICKETS: Dict[str, str] = {"T9.97": "item-97", "T9.98": "item-98", "T9.99": "item-99"}
NAMES: Dict[str, str] = {"ana": "Ana Martin", "ben": "Ben Stone", "lea": "Lea Fox"}


class FixedToolLookup(AdapterLookup):
    """A real lookup that hands back one given project tool and builds the Git host as usual."""

    def __init__(self, tool: ProjectToolAdapter) -> None:
        super().__init__()
        self.tool = tool

    ############################
    # Publicly Exposed Methods #
    ############################

    def project_tool(self, config: HarnessConfig, mapping: Optional[ColumnMapping] = None) -> ProjectToolAdapter:
        return self.tool


def account_of(person_id: str) -> ToolAccount:
    """Give the tool account of an active person of the project."""
    return ToolAccount(id=f"acct-{person_id}", display_name=NAMES[person_id], handle=f"{person_id}-pm")


def opaque_account_of(person_id: str) -> ToolAccount:
    """Give the account of a person as GitHub and Jira read an assignee: an opaque id, no handle."""
    return ToolAccount(id=f"acct-{person_id}", display_name=NAMES[person_id])


def ticket_item(ticket: str, closed: bool = False, holder: Optional[str] = None, opaque: bool = False) -> BoardItem:
    """Give the board item of a ticket, held by a person when one is named, with or without a handle."""
    return BoardItem(
        roadmap_id=ticket,
        kind=BoardItemKind.TICKET,
        title=f"Ticket {ticket}",
        tool_id=TICKETS[ticket],
        closed=closed,
        assignee=(opaque_account_of(holder) if opaque else account_of(holder)) if holder else None,
    )


def hold(tool: StandInTool, ticket: str, person_id: str) -> None:
    """Make a person the assignee of a ticket's item in the tool."""
    tool.add_item(ticket_item(ticket, holder=person_id))


def hold_opaque(tool: StandInTool, ticket: str, person_id: str) -> None:
    """Make a person the assignee of a ticket's item, read with an opaque id and no handle."""
    tool.add_item(ticket_item(ticket, holder=person_id, opaque=True))


def board_register() -> Tuple[BoardRecord, ...]:
    """Give the board records of the tickets of the project."""
    return tuple(
        BoardRecord(roadmap_id=ticket, kind=BoardItemKind.TICKET, title=f"Ticket {ticket}", tool_id=tool_id)
        for ticket, tool_id in TICKETS.items()
    )


def write_project(root: Path) -> Path:
    """Write a project folder: its Git folder, its harness.yaml and its tracked board file."""
    (root / ".git").mkdir(parents=True)
    (root / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
    BoardFile(root).write(BoardRegister(items=list(board_register())))
    return root
