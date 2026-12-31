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
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class StubPmToolAdapter(ProjectToolAdapter):
    """A project-management adapter that gives the simplest real answer to every operation, with no tool behind it.

    Attributes:
        ID (ClassVar[str]): ``stub``.
        DISPLAY_NAME (ClassVar[str]): ``Stub tool``.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): Labels and assignees.
    """

    ID: ClassVar[str] = "stub"
    DISPLAY_NAME: ClassVar[str] = "Stub tool"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset({PmCapability.LABELS, PmCapability.ASSIGNEES})

    ############################
    # Internal Helpers Methods #
    ############################

    def _item(self, tool_id: str, title: str = "Stub item") -> BoardItem:
        """Build the item every operation gives back.

        Args:
            tool_id (str): The tool's id of the item.
            title (str): The title of the item.

        Returns:
            BoardItem: A ticket with that id and title.
        """
        return BoardItem(roadmap_id="T0.01", kind=BoardItemKind.TICKET, title=title, tool_id=tool_id)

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
            Union[AccessCheck, Degradation]: An access check with no account.
        """
        return AccessCheck()

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        """Give the board.

        Returns:
            Union[ProjectBoard, Degradation]: The stub board.
        """
        return ProjectBoard(tool_id="board-1", name="Stub board")

    async def columns(self) -> Union[List[str], Degradation]:
        """List the columns of the board.

        Returns:
            Union[List[str], Degradation]: One column per ticket state.
        """
        return [state.value for state in ColumnMapping.STATES]

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Report no missing column.

        Args:
            mapping (ColumnMapping): The mapping to check, not read.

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
        """Give the item that would be created.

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
        return BoardItem(roadmap_id=roadmap_id, kind=kind, title=title, tool_id="1", labels=labels, milestone=milestone)

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        """Give the item as updated.

        Args:
            tool_id (str): The tool's id of the item.
            title (str): The new title.
            body (str): The new body, not read.
            labels (List[str]): The new labels.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        return self._item(tool_id, title).model_copy(update={"labels": labels})

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Give the item.

        Args:
            tool_id (str): The tool's id of the item.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        return self._item(tool_id)

    async def list_items(self) -> List[BoardItem]:
        """List the items of the board.

        Returns:
            List[BoardItem]: No item.
        """
        return []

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
        """Give the item in the column of the state.

        Args:
            tool_id (str): The tool's id of the item.
            state (TicketState): The state to move to.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        return self._item(tool_id).model_copy(update={"column": state})

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Give the item closed.

        Args:
            tool_id (str): The tool's id of the item.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        return self._item(tool_id).model_copy(update={"closed": True})

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Do nothing, the milestone exists.

        Args:
            name (str): The milestone, not read.

        Returns:
            Optional[Degradation]: ``None``.
        """
        return None

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Do nothing, the milestone is closed.

        Args:
            name (str): The milestone, not read.

        Returns:
            Optional[Degradation]: ``None``.
        """
        return None

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Do nothing, the labels exist.

        Args:
            labels (List[str]): The labels, not read.

        Returns:
            Optional[Degradation]: ``None``.
        """
        return None

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        """Give the item assigned to the account.

        Args:
            tool_id (str): The tool's id of the item.
            account (ToolAccount): The account.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        return self._item(tool_id).model_copy(update={"assignee": account})

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Do nothing, the item has no assignee.

        Args:
            tool_id (str): The tool's id of the item, not read.

        Returns:
            Optional[Degradation]: ``None``.
        """
        return None

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Give the account of the handle.

        Args:
            handle (str): The handle.

        Returns:
            Optional[ToolAccount]: The account.
        """
        return ToolAccount(id=handle, display_name=handle, handle=handle)

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Do nothing, the label is gone.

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
