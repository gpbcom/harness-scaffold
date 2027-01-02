"""A board that only answers reads, and records any call that would change it."""

from __future__ import annotations

# Standard library imports
from typing import List, NoReturn, Optional, Sequence, Union

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class StandInBoard(ProjectToolAdapter):
    """A real adapter over a list of items: it lists them, and refuses and records every other call."""

    def __init__(self, items: Sequence[BoardItem]) -> None:
        super().__init__()
        self.items = list(items)
        self.refused: List[str] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, operation: str) -> NoReturn:
        self.refused.append(operation)
        raise NotImplementedError(f"The stand-in board is read-only: {operation}.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def board_url(self) -> Optional[str]:
        return None

    async def check_access(self) -> Union[AccessCheck, Degradation]:
        self._refuse("check_access")

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        self._refuse("ensure_project")

    async def columns(self) -> Union[List[str], Degradation]:
        return [state.value for state in TicketState]

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        self._refuse("check_columns")

    async def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Union[BoardItem, Degradation]:
        self._refuse("create_item")

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        self._refuse("update_item")

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self._refuse("read_item")

    async def list_items(self) -> List[BoardItem]:
        return list(self.items)

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        self._refuse("link")

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        self._refuse("move_item")

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self._refuse("close_item")

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        self._refuse("ensure_milestone")

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        self._refuse("close_milestone")

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        self._refuse("ensure_labels")

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        self._refuse("assign")

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        self._refuse("unassign")

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        self._refuse("find_account")

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        self._refuse("remove_label")

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        self._refuse("file_issue")
