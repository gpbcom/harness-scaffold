from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, FrozenSet, List, Optional, Sequence, Tuple, Union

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
    SEProjectToolRateLimitedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class StandInTool(ProjectToolAdapter):
    ID: ClassVar[str] = "stand-in"
    DISPLAY_NAME: ClassVar[str] = "Stand-in tool"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset(PmCapability)
    BOARD_URL: ClassVar[str] = "https://stand-in.example/board"

    def __init__(
        self,
        unreachable: int = 0,
        unauthorized: bool = False,
        degraded: bool = False,
        closed: Sequence[str] = (),
        read_unreachable: int = 0,
    ) -> None:
        super().__init__()
        self.unreachable = unreachable
        self.unauthorized = unauthorized
        self.degraded = degraded
        self.closed = list(closed)
        self.read_unreachable = read_unreachable
        self.reads: List[str] = []
        self.filed: List[Tuple[str, str, List[str], str, FiledIssueKind]] = []
        self.issues: Dict[str, FiledIssue] = {}

    def _degradation(self, operation: str) -> Degradation:
        return Degradation(
            adapter=self.ID,
            operation=operation,
            reason="The stand-in cannot do it.",
            instead="Do it by hand.",
        )

    def check_access(self) -> Union[AccessCheck, Degradation]:
        if self.unauthorized:
            raise SEProjectToolUnauthorizedError(self.ID, "check_access", "The credential is refused.", "Renew it.")
        return AccessCheck()

    def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        return ProjectBoard(tool_id="1", name="stand-in", url=self.BOARD_URL)

    def columns(self) -> Union[List[str], Degradation]:
        return []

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
        return self._degradation("create_item")

    def update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]:
        return self._degradation("update_item")

    def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self.reads.append(tool_id)
        if len(self.reads) <= self.read_unreachable:
            raise SEProjectToolRateLimitedError(self.ID, "read_item", "The tool is rate limited.", "Try again.")
        return BoardItem(
            roadmap_id=tool_id,
            kind=BoardItemKind.TICKET,
            title="Stand-in item",
            tool_id=tool_id,
            closed=tool_id in self.closed,
        )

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

    def find_account(self, handle: str) -> Optional[ToolAccount]:
        return None

    def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        return None

    def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        self.filed.append((title, body, list(labels), fingerprint, kind))
        if len(self.filed) <= self.unreachable:
            raise SEProjectToolUnreachableError(self.ID, "file_issue", "The tool is unreachable.", "Try again.")
        if self.degraded:
            return self._degradation("file_issue")
        if fingerprint not in self.issues:
            self.issues[fingerprint] = FiledIssue(
                tool_id=f"PROJ-{len(self.issues) + 1}", fingerprint=fingerprint, kind=kind
            )
        return self.issues[fingerprint]

    def board_url(self) -> Optional[str]:
        return self.BOARD_URL
