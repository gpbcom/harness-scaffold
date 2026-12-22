from __future__ import annotations

# Standard library imports
from typing import ClassVar, FrozenSet, List, Optional, Tuple, Union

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
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class StandInTool(ProjectToolAdapter):
    """A project tool that records ``remove_label`` calls and degrades every other operation.

    Attributes:
        ID (ClassVar[str]): ``stand-in``.
        DISPLAY_NAME (ClassVar[str]): ``Stand-in tool``.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): Labels.
        removed (List[Tuple[str, str]]): The ``(tool_id, label)`` of each ``remove_label`` call.
        items (List[BoardItem]): The items the stand-in board holds.
    """

    ID: ClassVar[str] = "stand-in"
    DISPLAY_NAME: ClassVar[str] = "Stand-in tool"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset({PmCapability.LABELS})

    def __init__(self, items: Optional[List[BoardItem]] = None, result: Optional[Degradation] = None) -> None:
        super().__init__()
        self.removed: List[Tuple[str, str]] = []
        self.items: List[BoardItem] = items if items else []
        self.result = result

    def _no(self, operation: str) -> Degradation:
        return Degradation(adapter=self.ID, operation=operation, reason="Stand-in.", instead="Nothing.")

    def check_access(self) -> Union[AccessCheck, Degradation]:
        return self._no("check_access")

    def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        return self._no("ensure_project")

    def columns(self) -> Union[List[str], Degradation]:
        return self._no("columns")

    def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        return []

    def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Union[BoardItem, Degradation]:
        return self._no("create_item")

    def update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]:
        return self._no("update_item")

    def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        return self._no("read_item")

    def list_items(self) -> List[BoardItem]:
        return list(self.items)

    def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        return self._no("link")

    def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        return self._no("move_item")

    def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        return self._no("close_item")

    def ensure_milestone(self, name: str) -> Optional[Degradation]:
        return self._no("ensure_milestone")

    def close_milestone(self, name: str) -> Optional[Degradation]:
        return self._no("close_milestone")

    def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        return self._no("ensure_labels")

    def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        return self._no("assign")

    def unassign(self, tool_id: str) -> Optional[Degradation]:
        return self._no("unassign")

    def find_account(self, handle: str) -> Optional[ToolAccount]:
        return None

    def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        self.removed.append((tool_id, label))
        return self.result

    def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        return self._no("file_issue")

    def board_url(self) -> Optional[str]:
        return None
