from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import (
    BoardItemKind,
    FiledIssueKind,
    LinkKind,
    PmCapability,
    TicketState,
)
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolClaimedError,
    SEProjectToolColumnError,
    SEProjectToolRefusedError,
    SEProjectToolTransitionError,
)
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class FakePmToolAdapter(ProjectToolAdapter):
    """A project-management adapter kept in memory that passes the contract: no file, no network, no token."""

    ID: ClassVar[str] = "fake"
    DISPLAY_NAME: ClassVar[str] = "Fake tool"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset(
        {
            PmCapability.ASSIGNEES,
            PmCapability.LABELS,
            PmCapability.MILESTONES,
            PmCapability.PARENT_LINKS,
            PmCapability.TRANSITIONS,
        }
    )
    ACCOUNTS: ClassVar[Tuple[ToolAccount, ...]] = (
        ToolAccount(id="1", display_name="Ada Lovelace", handle="ada"),
        ToolAccount(id="2", display_name="Grace Hopper", handle="grace"),
    )

    def __init__(
        self,
        project: Optional[ProjectManagementConfig] = None,
        mapping: Optional[ColumnMapping] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(project, mapping)
        self.logger = logger if logger else getLogger(__name__)
        self.items: Dict[str, BoardItem] = {}
        self.columns_of: Dict[str, str] = {}
        self.issues: Dict[str, FiledIssue] = {}

    def _item(self, operation: str, tool_id: str) -> BoardItem:
        if tool_id not in self.items:
            raise self._error(
                SEProjectToolRefusedError,
                operation,
                f"No item has the id {tool_id!r}.",
                "Use the tool id of an item the adapter created.",
            )
        return self.items[tool_id]

    def _view(self, tool_id: str) -> BoardItem:
        item = self.items[tool_id]
        column = self.columns_of.get(tool_id)
        state = self.mapping.state_of(column) if self.mapping is not None and column is not None else None
        return item.model_copy(update={"column": state})

    def _add(
        self, kind: BoardItemKind, roadmap_id: str, title: str, labels: List[str], milestone: Optional[str]
    ) -> str:
        tool_id = f"item-{len(self.items) + 1}"
        full_title = title if title.startswith(roadmap_id) else f"{roadmap_id} {title}"
        self.items[tool_id] = BoardItem(
            roadmap_id=roadmap_id,
            kind=kind,
            title=full_title,
            tool_id=tool_id,
            labels=list(labels),
            milestone=milestone,
        )
        if self.mapping is not None:
            self.columns_of[tool_id] = self.mapping.column_for(TicketState.BACKLOG)
        return tool_id

    def board_url(self) -> Optional[str]:
        """Return the board address."""
        return "https://fake.example/board"

    async def check_access(self) -> Union[AccessCheck, Degradation]:
        """Report the first account, with nothing missing."""
        return AccessCheck(account=self.ACCOUNTS[0], granted=["write"], needed=["write"])

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        """Return the one board."""
        return ProjectBoard(tool_id="board-1", name="Fake board")

    async def columns(self) -> Union[List[str], Degradation]:
        """Return the mapped column names."""
        if self.mapping is None:
            return []
        return [self.mapping.column_for(state) for state in ColumnMapping.STATES]

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Return no state, since every column exists."""
        return []

    async def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Union[BoardItem, Degradation]:
        """Return the item of the roadmap ID, creating it the first time only."""
        for tool_id, item in self.items.items():
            if item.title.startswith(roadmap_id):
                return self._view(tool_id)
        return self._view(self._add(kind, roadmap_id, title, labels, milestone))

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        """Change the title and add the labels, keeping the ones a person added."""
        item = self._item("update_item", tool_id)
        merged = list(item.labels) + [label for label in labels if label not in item.labels]
        self.items[tool_id] = item.model_copy(update={"title": title, "labels": merged})
        return self._view(tool_id)

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Return one item."""
        self._item("read_item", tool_id)
        return self._view(tool_id)

    async def list_items(self) -> List[BoardItem]:
        """Return every item."""
        return [self._view(tool_id) for tool_id in self.items]

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        """Link two items, the blocked-by link as its closest equivalent."""
        if kind == LinkKind.BLOCKED_BY:
            self.logger.warning("Fake tool has no blocked-by link: %s uses relates-to for %s.", from_id, to_id)
            return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link="relates-to", exact=False)
        return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link="parent")

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        """Move one item to the column of the state, refusing backlog straight to done."""
        if self.mapping is None:
            raise self._error(
                SEProjectToolColumnError,
                "move_item",
                "No column mapping is set.",
                "Give the adapter a column mapping.",
            )
        self._item("move_item", tool_id)
        current = self.mapping.state_of(self.columns_of.get(tool_id, ""))
        if current == TicketState.BACKLOG and state == TicketState.DONE:
            raise self._error(
                SEProjectToolTransitionError,
                "move_item",
                "An item cannot go from backlog straight to done.",
                "Move it through the states between them.",
            )
        self.columns_of[tool_id] = self.mapping.column_for(state)
        return self._view(tool_id)

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Close one item, keeping its assignee."""
        item = self._item("close_item", tool_id)
        self.items[tool_id] = item.model_copy(update={"closed": True})
        return self._view(tool_id)

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Accept the milestone."""
        return None

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Accept the closing."""
        return None

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Accept the labels."""
        return None

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        """Assign an item to an account, refusing it when another account holds it."""
        item = self._item("assign", tool_id)
        holder = item.assignee
        if holder is not None and holder.id != account.id:
            raise self._error(
                SEProjectToolClaimedError,
                "assign",
                f"The item is held by {holder.display_name} ({holder.id}).",
                "Pick another item, or ask the holder to release it.",
            )
        self.items[tool_id] = item.model_copy(update={"assignee": account})
        return self._view(tool_id)

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Remove the assignee."""
        item = self._item("unassign", tool_id)
        self.items[tool_id] = item.model_copy(update={"assignee": None})
        return None

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Return the account of a handle, or ``None``."""
        for account in self.ACCOUNTS:
            if account.handle == handle:
                return account
        return None

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Remove one label."""
        item = self._item("remove_label", tool_id)
        self.items[tool_id] = item.model_copy(update={"labels": [name for name in item.labels if name != label]})
        return None

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        """File one issue per fingerprint."""
        if fingerprint not in self.issues:
            self.issues[fingerprint] = FiledIssue(
                tool_id=f"issue-{len(self.issues) + 1}", fingerprint=fingerprint, kind=kind
            )
        return self.issues[fingerprint]
