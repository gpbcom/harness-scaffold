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
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError, SEProjectToolError
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class StandInTool(ProjectToolAdapter):
    """An in-memory project tool for the tests of the claim before a ticket starts.

    Attributes:
        INTERFACE_VERSION (ClassVar[str]): ``2``, the version with coroutines.
        ID (ClassVar[str]): ``stand-in``.
        DISPLAY_NAME (ClassVar[str]): ``Stand-in``.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): Labels and assignees.
        items (Dict[str, Optional[str]]): The assignee handle of each tool item id, ``None`` when unassigned.
        accounts (List[str]): The handles of the tool's accounts.
        assignable (bool): When ``False``, the tool has no assignee field.
        assigns (List[Tuple[str, str]]): The item id and account handle of each ``assign`` call.
        unassigns (List[str]): The item id of each ``unassign`` call.
    """

    INTERFACE_VERSION: ClassVar[str] = "2"
    ID: ClassVar[str] = "stand-in"
    DISPLAY_NAME: ClassVar[str] = "Stand-in"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset({PmCapability.LABELS, PmCapability.ASSIGNEES})

    def __init__(
        self,
        items: Optional[Dict[str, Optional[str]]] = None,
        accounts: Optional[Sequence[str]] = None,
        assignable: bool = True,
    ) -> None:
        """Create the tool.

        Args:
            items (Optional[Dict[str, Optional[str]]]): The assignee handle of each tool item id.
            accounts (Optional[Sequence[str]]): The handles of the tool's accounts.
            assignable (bool): Whether the tool has an assignee field.
        """
        super().__init__()
        self.items: Dict[str, Optional[str]] = dict(items or {})
        self.accounts: List[str] = list(accounts or [])
        self.assignable = assignable
        self.assigns: List[Tuple[str, str]] = []
        self.unassigns: List[str] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _account(self, handle: str) -> ToolAccount:
        """Build the account of a handle.

        Args:
            handle (str): The handle.

        Returns:
            ToolAccount: The account.
        """
        return ToolAccount(id=f"acct-{handle}", display_name=handle, handle=handle)

    def _degradation(self, operation: str) -> Degradation:
        """Build the degradation of a tool with no assignee.

        Args:
            operation (str): The operation.

        Returns:
            Degradation: The degradation.
        """
        return Degradation(
            adapter=self.ID, operation=operation, reason="The tool has no assignee.", instead="Use the file."
        )

    def _find(self, tool_id: str) -> BoardItem:
        """Build one item.

        Args:
            tool_id (str): The tool's id of the item.

        Returns:
            BoardItem: The item.

        Raises:
            SEProjectToolError: If the tool does not know the item.
        """
        if tool_id not in self.items:
            raise SEProjectToolError(self.ID, "read_item", f"The item {tool_id} is not found.", "Check its id.")
        holder = self.items[tool_id]
        return BoardItem(
            roadmap_id="T0.00",
            kind=BoardItemKind.TICKET,
            title="A ticket",
            tool_id=tool_id,
            assignee=self._account(holder) if holder is not None and self.assignable else None,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def board_url(self) -> Optional[str]:
        """Give the address of the board.

        Returns:
            Optional[str]: ``None``.
        """
        return None

    async def check_access(self) -> Union[AccessCheck, Degradation]:
        """Report an account with nothing missing.

        Returns:
            Union[AccessCheck, Degradation]: An access check.
        """
        return AccessCheck()

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        """Give the board.

        Returns:
            Union[ProjectBoard, Degradation]: The board.
        """
        return ProjectBoard(tool_id="board-1", name="Stand-in board")

    async def columns(self) -> Union[List[str], Degradation]:
        """List the columns of the board.

        Returns:
            Union[List[str], Degradation]: One column per ticket state.
        """
        return [state.value for state in ColumnMapping.STATES]

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Report no missing column.

        Args:
            mapping (ColumnMapping): The mapping, not read.

        Returns:
            List[TicketState]: An empty list.
        """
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
        """Store and give a new unassigned item.

        Args:
            kind (BoardItemKind): The kind of item.
            roadmap_id (str): The roadmap ID.
            title (str): The title.
            body (str): The body, not read.
            labels (List[str]): The labels.
            milestone (Optional[str]): The milestone.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        tool_id = f"item-{len(self.items) + 1}"
        self.items[tool_id] = None
        return BoardItem(
            roadmap_id=roadmap_id, kind=kind, title=title, tool_id=tool_id, labels=labels, milestone=milestone
        )

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        """Give the item as it is.

        Args:
            tool_id (str): The tool's id of the item.
            title (str): The new title, not read.
            body (str): The new body, not read.
            labels (List[str]): The new labels, not read.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        return self._find(tool_id)

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Give the item.

        Args:
            tool_id (str): The tool's id of the item.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        return self._find(tool_id)

    async def list_items(self) -> List[BoardItem]:
        """List the items.

        Returns:
            List[BoardItem]: Every item.
        """
        return [self._find(tool_id) for tool_id in self.items]

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        """Give the exact link.

        Args:
            kind (LinkKind): The kind of link.
            from_id (str): The item the link starts from.
            to_id (str): The item it points to.

        Returns:
            Union[ItemLink, Degradation]: The link.
        """
        return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link=kind.value)

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        """Give the item as it is.

        Args:
            tool_id (str): The tool's id of the item.
            state (TicketState): The state, not read.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        return self._find(tool_id)

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Give the item as it is.

        Args:
            tool_id (str): The tool's id of the item.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        return self._find(tool_id)

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Do nothing.

        Args:
            name (str): The milestone, not read.

        Returns:
            Optional[Degradation]: ``None``.
        """
        return None

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Do nothing.

        Args:
            name (str): The milestone, not read.

        Returns:
            Optional[Degradation]: ``None``.
        """
        return None

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Do nothing.

        Args:
            labels (List[str]): The labels, not read.

        Returns:
            Optional[Degradation]: ``None``.
        """
        return None

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        """Record the call and assign the item to the account.

        Args:
            tool_id (str): The tool's id of the item.
            account (ToolAccount): The account.

        Returns:
            Union[BoardItem, Degradation]: The item, a degradation when the tool has no assignee.

        Raises:
            SEProjectToolClaimedError: If another account holds the item.
        """
        if not self.assignable:
            return self._degradation("assign")
        handle = account.handle or account.id
        self.assigns.append((tool_id, handle))
        holder = self.items.get(tool_id)
        if holder is not None and holder != handle:
            raise SEProjectToolClaimedError(self.ID, "assign", f"{tool_id} is held by {holder}.", "Ask the holder.")
        self._find(tool_id)
        self.items[tool_id] = handle
        return self._find(tool_id)

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Record the call and remove the assignee of the item.

        Args:
            tool_id (str): The tool's id of the item.

        Returns:
            Optional[Degradation]: ``None``, a degradation when the tool has no assignee.
        """
        if not self.assignable:
            return self._degradation("unassign")
        self.unassigns.append(tool_id)
        self._find(tool_id)
        self.items[tool_id] = None
        return None

    async def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]:
        """Read the assignee of the item.

        Args:
            tool_id (str): The tool's id of the item.

        Returns:
            Union[Optional[ToolAccount], Degradation]: The holder, a degradation when the tool has no assignee.
        """
        if not self.assignable:
            return self._degradation("assignee")
        return self._find(tool_id).assignee

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Give the account of the handle.

        Args:
            handle (str): The handle.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when unknown.
        """
        return self._account(handle) if handle in self.accounts else None

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Do nothing.

        Args:
            tool_id (str): The tool's id of the item, not read.
            label (str): The label, not read.

        Returns:
            Optional[Degradation]: ``None``.
        """
        return None

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        """Give the issue of the fingerprint.

        Args:
            title (str): The title, not read.
            body (str): The body, not read.
            labels (List[str]): The labels, not read.
            fingerprint (str): The fingerprint.
            kind (FiledIssueKind): The kind of issue.

        Returns:
            Union[FiledIssue, Degradation]: The issue.
        """
        return FiledIssue(tool_id=fingerprint, fingerprint=fingerprint, kind=kind)
