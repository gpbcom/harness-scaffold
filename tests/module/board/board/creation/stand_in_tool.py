from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union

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
)
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class StandInTool(ProjectToolAdapter):
    ID: ClassVar[str] = "stand-in"
    INTERFACE_VERSION: ClassVar[str] = "2"
    DISPLAY_NAME: ClassVar[str] = "Stand-in"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset(PmCapability)
    BOARD_URL: ClassVar[str] = "https://stand-in.example/board"
    WRITES: ClassVar[Tuple[str, ...]] = (
        "ensure_project",
        "ensure_milestone",
        "create_item",
        "link",
        "move_item",
        "update_item",
        "close_item",
        "ensure_labels",
        "assign",
        "remove_label",
    )

    def __init__(
        self,
        fail_on_create: Optional[int] = None,
        refuse_access: bool = False,
        token: str = "stand-in-secret-token",
    ) -> None:
        super().__init__()
        self.fail_on_create = fail_on_create
        self.refuse_access = refuse_access
        self.token = token
        self.items: Dict[str, BoardItem] = {}
        self.writes: List[str] = []
        self.links: List[Tuple[LinkKind, str, str]] = []
        self.calls: List[str] = []
        self.create_calls = 0

    def _call(self, name: str) -> None:
        self.calls.append(name)
        if name in self.WRITES:
            self.writes.append(name)

    def _find(self, operation: str, tool_id: str) -> BoardItem:
        for item in self.items.values():
            if item.tool_id == tool_id:
                return item
        raise SEProjectToolRefusedError(self.ID, operation, "The item is not found.", "Check its id.")

    def board_url(self) -> Optional[str]:
        self._call("board_url")
        return self.BOARD_URL

    async def check_access(self) -> Union[AccessCheck, Degradation]:
        self._call("check_access")
        if self.refuse_access:
            raise SEProjectToolUnauthorizedError(self.ID, "check_access", "The credential is refused.", "Renew it.")
        return AccessCheck()

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        self._call("ensure_project")
        return ProjectBoard(tool_id="1", name="stand-in", url=self.BOARD_URL)

    async def columns(self) -> Union[List[str], Degradation]:
        self._call("columns")
        return []

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        self._call("check_columns")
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
        self._call("create_item")
        self.create_calls += 1
        if self.create_calls == self.fail_on_create:
            raise SEProjectToolRefusedError(self.ID, "create_item", "The tool refuses the item.", "Try again.")
        if roadmap_id in self.items:
            return self.items[roadmap_id]
        tool_id = f"#{len(self.items) + 1}"
        item = BoardItem(
            roadmap_id=roadmap_id,
            kind=kind,
            title=title,
            tool_id=tool_id,
            url=f"https://stand-in.example/items/{len(self.items) + 1}",
            milestone=milestone,
            labels=labels,
        )
        self.items[roadmap_id] = item
        return item

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        self._call("update_item")
        item = self._find("update_item", tool_id).model_copy(update={"title": title})
        self.items[item.roadmap_id] = item
        return item

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self._call("read_item")
        return self._find("read_item", tool_id)

    async def list_items(self) -> List[BoardItem]:
        self._call("list_items")
        return list(self.items.values())

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        self._call("link")
        self.links.append((kind, from_id, to_id))
        return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link=kind.value)

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        self._call("move_item")
        return await self.read_item(tool_id)

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self._call("close_item")
        return await self.read_item(tool_id)

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        self._call("ensure_milestone")
        return None

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        self._call("close_milestone")
        return None

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        self._call("ensure_labels")
        return None

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        self._call("assign")
        return await self.read_item(tool_id)

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        self._call("unassign")
        return None

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        self._call("find_account")
        return None

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        self._call("remove_label")
        return None

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        self._call("file_issue")
        raise SEProjectToolRefusedError(self.ID, "file_issue", "The stand-in files no issue.", "Use another tool.")
