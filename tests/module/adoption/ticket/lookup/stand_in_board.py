"""A board that lists its items, or fails to, and records any call that would change it."""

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


class BoardRecorder(ProjectToolAdapter):
    """A real adapter over a list of items: it lists them, or raises ``failure``, and records every write."""

    def __init__(self, items: Sequence[BoardItem] = (), failure: Optional[Exception] = None) -> None:
        super().__init__()
        self.items = list(items)
        self.failure = failure
        self.listings = 0
        self.writes: List[str] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _write(self, operation: str) -> NoReturn:
        self.writes.append(operation)
        raise NotImplementedError(f"The stand-in board is read-only: {operation}.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def board_url(self) -> Optional[str]:
        return None

    async def check_access(self) -> Union[AccessCheck, Degradation]:
        raise NotImplementedError

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        self._write("ensure_project")

    async def columns(self) -> Union[List[str], Degradation]:
        raise NotImplementedError

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        raise NotImplementedError

    async def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Union[BoardItem, Degradation]:
        self._write("create_item")

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        self._write("update_item")

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        raise NotImplementedError

    async def list_items(self) -> List[BoardItem]:
        self.listings += 1
        if self.failure is not None:
            raise self.failure
        return list(self.items)

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        self._write("link")

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        self._write("move_item")

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self._write("close_item")

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        self._write("ensure_milestone")

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        self._write("close_milestone")

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        self._write("ensure_labels")

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        self._write("assign")

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        self._write("unassign")

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        raise NotImplementedError

    async def comment(self, tool_id: str, body: str) -> Optional[Degradation]:
        self._write("comment")

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        self._write("remove_label")

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        self._write("file_issue")
