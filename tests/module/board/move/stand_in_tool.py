from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, FrozenSet, List, Optional, Union

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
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
    SEProjectToolRefusedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class StandInTool(ProjectToolAdapter):
    """An in-memory project tool for the tests of the moves of a card, with switches that make it fail."""

    INTERFACE_VERSION: ClassVar[str] = "2"
    ID: ClassVar[str] = "stand-in"
    DISPLAY_NAME: ClassVar[str] = "Stand-in"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset(
        {PmCapability.TRANSITIONS, PmCapability.MILESTONES, PmCapability.ASSIGNEES}
    )

    def __init__(self, mapping: Optional[ColumnMapping] = None) -> None:
        super().__init__(mapping=mapping)
        self.items: Dict[str, BoardItem] = {}
        self.calls: List[str] = []
        self.unreachable: bool = False
        self.unauthorized: bool = False
        self.missing: List[TicketState] = []
        self.refuse_close: bool = False
        self.degrade_moves: bool = False

    ############################
    # Internal Helpers Methods #
    ############################

    def _reach(self, operation: str) -> None:
        if self.unreachable:
            raise SEProjectToolUnreachableError(self.ID, operation, "The tool cannot be reached.", "Try again later.")

    def _authorise(self, operation: str) -> None:
        self._reach(operation)
        if self.unauthorized:
            raise SEProjectToolUnauthorizedError(
                self.ID, operation, "The credential is refused.", "Set the credential."
            )

    def _find(self, operation: str, tool_id: str) -> BoardItem:
        if tool_id not in self.items:
            raise SEProjectToolRefusedError(self.ID, operation, f"The item {tool_id} is not found.", "Check its id.")
        return self.items[tool_id]

    ############################
    # Publicly Exposed Methods #
    ############################

    def add_item(self, item: BoardItem) -> None:
        assert item.tool_id is not None
        self.items[item.tool_id] = item

    def board_url(self) -> Optional[str]:
        self._reach("board_url")
        return None

    async def check_access(self) -> Union[AccessCheck, Degradation]:
        self._reach("check_access")
        return AccessCheck()

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        self._reach("ensure_project")
        return ProjectBoard(tool_id="board-1", name="Stand-in board")

    async def columns(self) -> Union[List[str], Degradation]:
        self._reach("columns")
        return [state.value for state in ColumnMapping.STATES]

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        self._authorise("check_columns")
        return list(self.missing)

    async def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Union[BoardItem, Degradation]:
        self._reach("create_item")
        item = BoardItem(roadmap_id=roadmap_id, kind=kind, title=title, tool_id=f"#{len(self.items) + 1}")
        self.add_item(item)
        return item

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        self._reach("update_item")
        item = self._find("update_item", tool_id)
        self.items[tool_id] = item.model_copy(update={"title": title})
        return self.items[tool_id]

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self._reach("read_item")
        return self._find("read_item", tool_id)

    async def list_items(self) -> List[BoardItem]:
        self._reach("list_items")
        return list(self.items.values())

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        self._reach("link")
        return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link=kind.value)

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        self._authorise("move_item")
        item = self._find("move_item", tool_id)
        if self.degrade_moves:
            return Degradation(
                adapter=self.ID,
                operation="move_item",
                reason="The tool cannot move items.",
                instead="Move the card by hand.",
            )
        self.calls.append(f"move {tool_id} {state.value}")
        self.items[tool_id] = item.model_copy(update={"column": state})
        return self.items[tool_id]

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self._reach("close_item")
        item = self._find("close_item", tool_id)
        if self.refuse_close:
            raise SEProjectToolRefusedError(self.ID, "close_item", "The tool refuses to close it.", "Close it by hand.")
        self.calls.append(f"close {tool_id}")
        self.items[tool_id] = item.model_copy(update={"closed": True})
        return self.items[tool_id]

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        self._reach("ensure_milestone")
        return None

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        self._reach("close_milestone")
        self.calls.append(f"close-milestone {name}")
        return None

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        self._reach("ensure_labels")
        return None

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        self._reach("assign")
        item = self._find("assign", tool_id)
        self.calls.append(f"assign {tool_id} {account.id}")
        self.items[tool_id] = item.model_copy(update={"assignee": account})
        return self.items[tool_id]

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        self._reach("unassign")
        item = self._find("unassign", tool_id)
        self.calls.append(f"unassign {tool_id}")
        self.items[tool_id] = item.model_copy(update={"assignee": None})
        return None

    async def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]:
        self._reach("assignee")
        return self._find("assignee", tool_id).assignee

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        self._reach("find_account")
        return None

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        self._reach("remove_label")
        return None

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        self._reach("file_issue")
        return FiledIssue(tool_id=fingerprint, fingerprint=fingerprint, kind=kind)
