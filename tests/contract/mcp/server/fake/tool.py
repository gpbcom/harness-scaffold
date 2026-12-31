from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import List, Optional, Union

# First-party imports
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.fake.tool import FakePmToolAdapter


class RecordingPmTool(FakePmToolAdapter):
    """The in-memory project tool of the contract suite, which records the name of each writing operation called."""

    def __init__(
        self,
        project: Optional[ProjectManagementConfig] = None,
        mapping: Optional[ColumnMapping] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(project, mapping, logger)
        self.writes: List[str] = []

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        self.writes.append("ensure_project")
        return await super().ensure_project()

    async def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Union[BoardItem, Degradation]:
        self.writes.append("create_item")
        return await super().create_item(kind, roadmap_id, title, body, labels, milestone)

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        self.writes.append("update_item")
        return await super().update_item(tool_id, title, body, labels)

    async def comment(self, tool_id: str, body: str) -> Optional[Degradation]:
        self.writes.append("comment")
        return await super().comment(tool_id, body)

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        self.writes.append("link")
        return await super().link(kind, from_id, to_id)

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        self.writes.append("move_item")
        return await super().move_item(tool_id, state)

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self.writes.append("close_item")
        return await super().close_item(tool_id)

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        self.writes.append("ensure_milestone")
        return await super().ensure_milestone(name)

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        self.writes.append("close_milestone")
        return await super().close_milestone(name)

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        self.writes.append("ensure_labels")
        return await super().ensure_labels(labels)

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        self.writes.append("assign")
        return await super().assign(tool_id, account)

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        self.writes.append("unassign")
        return await super().unassign(tool_id)

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        self.writes.append("remove_label")
        return await super().remove_label(tool_id, label)

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        self.writes.append("file_issue")
        return await super().file_issue(title, body, labels, fingerprint, kind)
