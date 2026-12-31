from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, FrozenSet, List, Optional, Union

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
    """An in-memory project tool for the tests of the claim, with its assignees.

    Attributes:
        ID (ClassVar[str]): ``stand-in``.
        DISPLAY_NAME (ClassVar[str]): ``Stand-in``.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): Labels and assignees.
        no_assignee (bool): When ``True``, the tool has no assignee field.
        calls (List[str]): One entry per write, ``assign <tool id> <account id>`` or ``unassign <tool id>``.
        items (Dict[str, BoardItem]): The items by tool id.
        accounts (Dict[str, ToolAccount]): The accounts by handle.
    """

    ID: ClassVar[str] = "stand-in"
    INTERFACE_VERSION: ClassVar[str] = "2"
    DISPLAY_NAME: ClassVar[str] = "Stand-in"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset({PmCapability.LABELS, PmCapability.ASSIGNEES})

    def __init__(self) -> None:
        """Create an empty tool."""
        super().__init__()
        self.no_assignee: bool = False
        self.calls: List[str] = []
        self.items: Dict[str, BoardItem] = {}
        self.accounts: Dict[str, ToolAccount] = {}
        self.raced: Optional[ToolAccount] = None
        self.read_back: Optional[ToolAccount] = None
        self.failure: Optional[SEProjectToolError] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _fail(self) -> None:
        """Raise the error set by ``fail_with``, once."""
        if self.failure is not None:
            error, self.failure = self.failure, None
            raise error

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
        """Find one item.

        Args:
            tool_id (str): The tool's id of the item.

        Returns:
            BoardItem: The item.

        Raises:
            SEProjectToolError: If the tool does not know the item.
        """
        if tool_id not in self.items:
            raise SEProjectToolError(self.ID, "read_item", f"The item {tool_id} is not found.", "Check its id.")
        return self.items[tool_id]

    ############################
    # Publicly Exposed Methods #
    ############################

    def add_item(self, item: BoardItem) -> None:
        """Store an item by its tool id.

        Args:
            item (BoardItem): The item, with a tool id.
        """
        assert item.tool_id is not None
        self.items[item.tool_id] = item

    def add_account(self, account: ToolAccount) -> None:
        """Store an account by its handle.

        Args:
            account (ToolAccount): The account, with a handle.
        """
        assert account.handle is not None
        self.accounts[account.handle] = account

    def race_with(self, account: ToolAccount) -> None:
        """Make the assignee read that follows the next assign answer with another account.

        Args:
            account (ToolAccount): The account that won the race.
        """
        self.raced = account

    def fail_with(self, error: SEProjectToolError) -> None:
        """Make the next read, assign or unassign raise an error.

        Args:
            error (SEProjectToolError): The error to raise.
        """
        self.failure = error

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
        """Store and give a new item.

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
        item = BoardItem(
            roadmap_id=roadmap_id,
            kind=kind,
            title=title,
            tool_id=f"item-{len(self.items) + 1}",
            labels=labels,
            milestone=milestone,
        )
        self.add_item(item)
        return item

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

        Raises:
            SEProjectToolError: If the tool fails or does not know the item.
        """
        self._fail()
        return self._find(tool_id)

    async def list_items(self) -> List[BoardItem]:
        """List the items.

        Returns:
            List[BoardItem]: Every item.
        """
        return list(self.items.values())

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
        """Assign the item to the account.

        Args:
            tool_id (str): The tool's id of the item.
            account (ToolAccount): The account.

        Returns:
            Union[BoardItem, Degradation]: The item, a degradation when the tool has no assignee.

        Raises:
            SEProjectToolClaimedError: If another account holds the item.
        """
        self._fail()
        if self.no_assignee:
            return self._degradation("assign")
        self.read_back, self.raced = self.raced, None
        item = self._find(tool_id)
        holder = item.assignee
        if holder is not None and holder.id != account.id:
            raise SEProjectToolClaimedError(
                self.ID, "assign", f"{tool_id} is held by {holder.display_name} ({holder.id}).", "Ask the holder."
            )
        if holder is not None:
            return item
        self.calls.append(f"assign {tool_id} {account.id}")
        self.items[tool_id] = item.model_copy(update={"assignee": account})
        return self.items[tool_id]

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Remove the assignee of the item.

        Args:
            tool_id (str): The tool's id of the item.

        Returns:
            Optional[Degradation]: ``None``, a degradation when the tool has no assignee.
        """
        self._fail()
        if self.no_assignee:
            return self._degradation("unassign")
        item = self._find(tool_id)
        self.calls.append(f"unassign {tool_id}")
        self.items[tool_id] = item.model_copy(update={"assignee": None})
        return None

    async def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]:
        """Read the assignee of the item.

        Args:
            tool_id (str): The tool's id of the item.

        Returns:
            Union[Optional[ToolAccount], Degradation]: The racing account after an assign, else the holder.
        """
        if self.no_assignee:
            return self._degradation("assignee")
        if self.read_back is not None:
            account, self.read_back = self.read_back, None
            return account
        return self._find(tool_id).assignee

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Give the account of the handle.

        Args:
            handle (str): The handle.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when unknown.
        """
        return self.accounts.get(handle)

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
