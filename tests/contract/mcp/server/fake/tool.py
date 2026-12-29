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

    def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        self.writes.append("ensure_project")
        return super().ensure_project()

    def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Union[BoardItem, Degradation]:
        self.writes.append("create_item")
        return super().create_item(kind, roadmap_id, title, body, labels, milestone)

    def update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]:
        self.writes.append("update_item")
        return super().update_item(tool_id, title, body, labels)

    def comment(self, tool_id: str, body: str) -> Optional[Degradation]:
        self.writes.append("comment")
        return super().comment(tool_id, body)

    def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        self.writes.append("link")
        return super().link(kind, from_id, to_id)

    def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        self.writes.append("move_item")
        return super().move_item(tool_id, state)

    def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self.writes.append("close_item")
        return super().close_item(tool_id)

    def ensure_milestone(self, name: str) -> Optional[Degradation]:
        self.writes.append("ensure_milestone")
        return super().ensure_milestone(name)

    def close_milestone(self, name: str) -> Optional[Degradation]:
        self.writes.append("close_milestone")
        return super().close_milestone(name)

    def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        self.writes.append("ensure_labels")
        return super().ensure_labels(labels)

    def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        self.writes.append("assign")
        return super().assign(tool_id, account)

    def unassign(self, tool_id: str) -> Optional[Degradation]:
        self.writes.append("unassign")
        return super().unassign(tool_id)

    def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        self.writes.append("remove_label")
        return super().remove_label(tool_id, label)

    def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        self.writes.append("file_issue")
        return super().file_issue(title, body, labels, fingerprint, kind)
