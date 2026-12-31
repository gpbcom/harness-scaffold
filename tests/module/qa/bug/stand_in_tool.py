from __future__ import annotations

# Standard library imports
from time import monotonic
from typing import ClassVar, Dict, FrozenSet, List, Optional, Sequence, Tuple, Type, Union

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
    SEProjectToolError,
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
        file_error: Type[SEProjectToolError] = SEProjectToolUnreachableError,
        read_error: Type[SEProjectToolError] = SEProjectToolRateLimitedError,
        read_degraded: bool = False,
        check_degraded: bool = False,
    ) -> None:
        super().__init__()
        self.unreachable = unreachable
        self.unauthorized = unauthorized
        self.degraded = degraded
        self.closed = list(closed)
        self.read_unreachable = read_unreachable
        self.file_error = file_error
        self.read_error = read_error
        self.read_degraded = read_degraded
        self.check_degraded = check_degraded
        self.checks = 0
        self.raised: List[SEProjectToolError] = []
        self.moments: List[float] = []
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

    def _failure(self, error_class: Type[SEProjectToolError], operation: str) -> SEProjectToolError:
        error = error_class(self.ID, operation, "The stand-in refuses the call.", "Try again.")
        self.raised.append(error)
        return error

    def board_url(self) -> Optional[str]:
        return self.BOARD_URL

    async def check_access(self) -> Union[AccessCheck, Degradation]:
        self.checks += 1
        if self.unauthorized:
            raise self._failure(SEProjectToolUnauthorizedError, "check_access")
        if self.check_degraded:
            return self._degradation("check_access")
        return AccessCheck()

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        return ProjectBoard(tool_id="1", name="stand-in", url=self.BOARD_URL)

    async def columns(self) -> Union[List[str], Degradation]:
        return []

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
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
        return self._degradation("create_item")

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        return self._degradation("update_item")

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self.reads.append(tool_id)
        self.moments.append(monotonic())
        if len(self.reads) <= self.read_unreachable:
            raise self._failure(self.read_error, "read_item")
        if self.read_degraded:
            return self._degradation("read_item")
        return BoardItem(
            roadmap_id=tool_id,
            kind=BoardItemKind.TICKET,
            title="Stand-in item",
            tool_id=tool_id,
            closed=tool_id in self.closed,
        )

    async def list_items(self) -> List[BoardItem]:
        return []

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        return self._degradation("link")

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        return self._degradation("move_item")

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        return self._degradation("close_item")

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        return None

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        return None

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        return None

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        return self._degradation("assign")

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        return None

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        return None

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        return None

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        self.filed.append((title, body, list(labels), fingerprint, kind))
        self.moments.append(monotonic())
        if len(self.filed) <= self.unreachable:
            raise self._failure(self.file_error, "file_issue")
        if self.degraded:
            return self._degradation("file_issue")
        if fingerprint not in self.issues:
            self.issues[fingerprint] = FiledIssue(
                tool_id=f"PROJ-{len(self.issues) + 1}", fingerprint=fingerprint, kind=kind
            )
        return self.issues[fingerprint]
