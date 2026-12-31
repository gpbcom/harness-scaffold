from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, FrozenSet, List, Optional, Union

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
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


class NoToolAdapter(ProjectToolAdapter):
    """The "no tool" project-management adapter, for a roadmap kept in files only (REQ-T04-06).

    Attributes:
        ID (ClassVar[str]): The id of the adapter, ``none``.
        DISPLAY_NAME (ClassVar[str]): The name shown to people.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): Nothing, as there is no tool.
        NOTICE (ClassVar[str]): The sentence logged once and returned as the reason of every degradation.
        INSTEAD (ClassVar[str]): What the person can do instead.
        reported (bool): Whether the notice was already logged on this instance.
        logger (Logger): Logger of the adapter.

    Notes:
        - **Every call is a no-op that says so once per run**: the notice is logged at ``INFO`` the first time, and
          at ``DEBUG`` on every call.
        - It never raises, writes no file and opens no network connection.
    """

    ID: ClassVar[str] = "none"
    DISPLAY_NAME: ClassVar[str] = "No tool"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset()
    NOTICE: ClassVar[str] = "No project-management tool is set: the roadmap stays in files only."
    INSTEAD: ClassVar[str] = "Keep the roadmap in its files, or set project-management.tool in harness.yaml."

    def __init__(
        self,
        project: Optional[ProjectManagementConfig] = None,
        mapping: Optional[ColumnMapping] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the adapter.

        Args:
            project (Optional[ProjectManagementConfig]): The project-management configuration.
            mapping (Optional[ColumnMapping]): The columns of the ticket states.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(project, mapping)
        self.reported = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _no_op(self, operation: str) -> Degradation:
        """Say that an operation does nothing, and return its degradation.

        Args:
            operation (str): The operation called.

        Returns:
            Degradation: The degradation saying no tool is set.
        """
        if not self.reported:
            self.logger.info("%s", self.NOTICE)
            self.reported = True
        self.logger.debug("%s does nothing: no tool is set.", operation)
        return Degradation(adapter=self.ID, operation=operation, reason=self.NOTICE, instead=self.INSTEAD)

    ############################
    # Publicly Exposed Methods #
    ############################

    def board_url(self) -> Optional[str]:
        """Report that no board has an address.

        Returns:
            Optional[str]: Always ``None``.
        """
        self._no_op("board_url")
        self.logger.debug("board_url: no board has an address.")
        return None

    async def check_access(self) -> Union[AccessCheck, Degradation]:
        """Report that no access can be checked.

        Returns:
            Union[AccessCheck, Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("check_access")

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        """Report that no board exists.

        Returns:
            Union[ProjectBoard, Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("ensure_project")

    async def columns(self) -> Union[List[str], Degradation]:
        """Report that no columns exist.

        Returns:
            Union[List[str], Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("columns")

    async def create_item(
        self, kind: BoardItemKind, roadmap_id: str, title: str, body: str, labels: List[str], milestone: Optional[str]
    ) -> Union[BoardItem, Degradation]:
        """Report that no item is created.

        Args:
            kind (BoardItemKind): Ignored, as no tool is set.
            roadmap_id (str): Ignored, as no tool is set.
            title (str): Ignored, as no tool is set.
            body (str): Ignored, as no tool is set.
            labels (List[str]): Ignored, as no tool is set.
            milestone (Optional[str]): Ignored, as no tool is set.

        Returns:
            Union[BoardItem, Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("create_item")

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        """Report that no item is updated.

        Args:
            tool_id (str): Ignored, as no tool is set.
            title (str): Ignored, as no tool is set.
            body (str): Ignored, as no tool is set.
            labels (List[str]): Ignored, as no tool is set.

        Returns:
            Union[BoardItem, Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("update_item")

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Report that no item is read.

        Args:
            tool_id (str): Ignored, as no tool is set.

        Returns:
            Union[BoardItem, Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("read_item")

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        """Report that no link is made.

        Args:
            kind (LinkKind): Ignored, as no tool is set.
            from_id (str): Ignored, as no tool is set.
            to_id (str): Ignored, as no tool is set.

        Returns:
            Union[ItemLink, Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("link")

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        """Report that no item is moved.

        Args:
            tool_id (str): Ignored, as no tool is set.
            state (TicketState): Ignored, as no tool is set.

        Returns:
            Union[BoardItem, Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("move_item")

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Report that no item is closed.

        Args:
            tool_id (str): Ignored, as no tool is set.

        Returns:
            Union[BoardItem, Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("close_item")

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Report that no milestone is created.

        Args:
            name (str): Ignored, as no tool is set.

        Returns:
            Optional[Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("ensure_milestone")

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Report that no milestone is closed.

        Args:
            name (str): Ignored, as no tool is set.

        Returns:
            Optional[Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("close_milestone")

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Report that no label is created.

        Args:
            labels (List[str]): Ignored, as no tool is set.

        Returns:
            Optional[Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("ensure_labels")

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        """Report that no item is assigned, and never refuse a claim.

        Args:
            tool_id (str): Ignored, as no tool is set.
            account (ToolAccount): Ignored, as no tool is set.

        Returns:
            Union[BoardItem, Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("assign")

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Report that no item is unassigned.

        Args:
            tool_id (str): Ignored, as no tool is set.

        Returns:
            Optional[Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("unassign")

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Report that no label is removed.

        Args:
            tool_id (str): Ignored, as no tool is set.
            label (str): Ignored, as no tool is set.

        Returns:
            Optional[Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("remove_label")

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        """Report that no issue is filed.

        Args:
            title (str): Ignored, as no tool is set.
            body (str): Ignored, as no tool is set.
            labels (List[str]): Ignored, as no tool is set.
            fingerprint (str): Ignored, as no tool is set.
            kind (FiledIssueKind): Ignored, as no tool is set.

        Returns:
            Union[FiledIssue, Degradation]: The degradation saying no tool is set.
        """
        return self._no_op("file_issue")

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Report that no column is missing.

        Args:
            mapping (ColumnMapping): Ignored, as no tool is set.

        Returns:
            List[TicketState]: Always empty.
        """
        self._no_op("check_columns")
        self.logger.debug("check_columns: no column is missing.")
        return []

    async def list_items(self) -> List[BoardItem]:
        """Report that no item exists.

        Returns:
            List[BoardItem]: Always empty.
        """
        self._no_op("list_items")
        self.logger.debug("list_items: no item is listed.")
        return []

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Report that no account is found.

        Args:
            handle (str): Ignored, as no tool is set.

        Returns:
            Optional[ToolAccount]: Always ``None``.
        """
        self._no_op("find_account")
        self.logger.debug("find_account: no account is found.")
        return None
