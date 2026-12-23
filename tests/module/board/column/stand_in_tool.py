from __future__ import annotations

# Standard library imports
from typing import ClassVar, FrozenSet, List, Optional, Union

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
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolUnreachableError
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class StandInTool(ProjectToolAdapter):
    """A project tool for the tests of the columns: only ``check_columns`` answers anything.

    Attributes:
        ID (ClassVar[str]): ``stand-in``.
        DISPLAY_NAME (ClassVar[str]): ``Stand-in``.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): The moves of an item.
        missing (List[TicketState]): The states ``check_columns`` reports.
        unreachable (bool): When ``True``, ``check_columns`` cannot reach the tool.
    """

    ID: ClassVar[str] = "stand-in"
    DISPLAY_NAME: ClassVar[str] = "Stand-in"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset({PmCapability.TRANSITIONS})

    def __init__(self) -> None:
        super().__init__()
        self.missing: List[TicketState] = []
        self.unreachable: bool = False

    ############################
    # Internal Helpers Methods #
    ############################

    def _degradation(self, operation: str) -> Degradation:
        return Degradation(adapter=self.ID, operation=operation, reason="The stand-in does not do it.", instead="None.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_access(self) -> Union[AccessCheck, Degradation]:
        return AccessCheck()

    def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        return self._degradation("ensure_project")

    def columns(self) -> Union[List[str], Degradation]:
        return self._degradation("columns")

    def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        if self.unreachable:
            raise SEProjectToolUnreachableError(
                self.ID, "check_columns", "The tool cannot be reached.", "Try again later."
            )
        return list(self.missing)

    def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Union[BoardItem, Degradation]:
        return self._degradation("create_item")

    def update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]:
        return self._degradation("update_item")

    def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        return self._degradation("read_item")

    def list_items(self) -> List[BoardItem]:
        return []

    def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        return self._degradation("link")

    def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        return self._degradation("move_item")

    def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        return self._degradation("close_item")

    def ensure_milestone(self, name: str) -> Optional[Degradation]:
        return None

    def close_milestone(self, name: str) -> Optional[Degradation]:
        return None

    def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        return None

    def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        return self._degradation("assign")

    def unassign(self, tool_id: str) -> Optional[Degradation]:
        return None

    def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]:
        return self._degradation("assignee")

    def find_account(self, handle: str) -> Optional[ToolAccount]:
        return None

    def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        return None

    def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        return self._degradation("file_issue")

    def board_url(self) -> Optional[str]:
        return None
