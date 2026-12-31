from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import ClassVar, FrozenSet, List, Optional, Tuple, Type, Union

# First-party imports
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.description.description import ToolDescription
from hscaffold.model.extension.adapter.pm.enums import (
    BoardItemKind,
    FiledIssueKind,
    LinkKind,
    PmCapability,
    TicketState,
)
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.extension.registry.contract.contract import RegistryContract
from hscaffold.model.extension.registry.enums import RegistryKind


class ProjectToolAdapter(ABC):
    """Interface of a project-management tool adapter (I-T04-01), with the logic every adapter shares.

    Attributes:
        INTERFACE_VERSION (ClassVar[str]): The interface version the adapter speaks.
        OPERATIONS (ClassVar[Tuple[str, ...]]): The operations every adapter implements.
        CONTRACT (ClassVar[RegistryContract]): The contract the registry checks a project tool against.
        ID (ClassVar[str]): The kebab-case id of the adapter, set by each adapter.
        DISPLAY_NAME (ClassVar[str]): The name shown to people, set by each adapter.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): What the tool can do natively.
        project (Optional[ProjectManagementConfig]): The project-management section of the configuration.
        mapping (Optional[ColumnMapping]): The columns of the ticket states.
        logger (Logger): Logger of the adapter.

    Notes:
        - This is interface version 2, the only one the engine supports (D65).
        - Every operation that calls the tool is a coroutine, so that the network input and output of an adapter
          never blocks the event loop (REQ-T01-10). ``describe`` and ``board_url`` call no tool and stay
          synchronous.
        - An adapter imports the engine's models and interfaces, never another adapter.
        - **An operation the tool cannot do returns a ``Degradation``**, and a failure raises an
          ``SEProjectToolError``.
    """

    INTERFACE_VERSION: ClassVar[str] = "2"
    OPERATIONS: ClassVar[Tuple[str, ...]] = (
        "describe",
        "check_access",
        "ensure_project",
        "columns",
        "check_columns",
        "create_item",
        "update_item",
        "read_item",
        "list_items",
        "link",
        "move_item",
        "close_item",
        "ensure_milestone",
        "close_milestone",
        "ensure_labels",
        "assign",
        "unassign",
        "find_account",
        "remove_label",
        "file_issue",
        "board_url",
    )
    CONTRACT: ClassVar[RegistryContract] = RegistryContract(
        kind=RegistryKind.PM_TOOL,
        interface_versions=["2"],
        operations=list(OPERATIONS),
    )
    ID: ClassVar[str]
    DISPLAY_NAME: ClassVar[str]
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset()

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
        self.project = project
        self.mapping = mapping
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _degrade(self, operation: str, reason: str, instead: str) -> Degradation:
        """Report an operation the tool cannot do, and what is done instead.

        Args:
            operation (str): The operation that degrades.
            reason (str): Why the tool cannot do it.
            instead (str): What is done instead.

        Returns:
            Degradation: The degradation to return to the caller.
        """
        self.logger.warning("%s cannot do %s: %s.", self.ID, operation, reason)
        return Degradation(adapter=self.ID, operation=operation, reason=reason, instead=instead)

    def _error(
        self, error_class: Type[SEProjectToolError], operation: str, cause: str, action: str
    ) -> SEProjectToolError:
        """Build the error of a failed operation, for ``raise self._error(...)``.

        Args:
            error_class (Type[SEProjectToolError]): The class of the error.
            operation (str): The operation that failed.
            cause (str): Why it failed.
            action (str): What the person can do.

        Returns:
            SEProjectToolError: The error to raise.
        """
        self.logger.error("%s failed %s: %s.", self.ID, operation, cause)
        return error_class(self.ID, operation, cause, action)

    ############################
    # Publicly Exposed Methods #
    ############################

    def describe(self) -> ToolDescription:
        """Describe the adapter.

        Returns:
            ToolDescription: Its id, interface version and capabilities sorted by value.
        """
        capabilities = sorted(self.CAPABILITIES, key=lambda capability: capability.value)
        self.logger.debug("Described %s with %d capabilities.", self.ID, len(capabilities))
        return ToolDescription(tool_id=self.ID, interface_version=self.INTERFACE_VERSION, capabilities=capabilities)

    @abstractmethod
    def board_url(self) -> Optional[str]:
        """Give the address of the board.

        Returns:
            Optional[str]: The address, ``None`` when there is none.
        """

    @abstractmethod
    async def check_access(self) -> Union[AccessCheck, Degradation]:
        """Check what the account in use may do.

        Returns:
            Union[AccessCheck, Degradation]: The account, the rights granted and the rights needed.

        Raises:
            SEProjectToolUnauthorizedError: When the credentials are refused.
        """

    @abstractmethod
    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        """Find the project board, or create it.

        Returns:
            Union[ProjectBoard, Degradation]: The board.

        Raises:
            SEProjectToolRefusedError: When the tool refuses to create it.
        """

    @abstractmethod
    async def columns(self) -> Union[List[str], Degradation]:
        """List the columns of the board.

        Returns:
            Union[List[str], Degradation]: The column names.

        Raises:
            SEProjectToolUnauthorizedError: When the credentials are refused.
            SEProjectToolUnreachableError: When the tool cannot be reached.
        """

    @abstractmethod
    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Find the states whose column is missing.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The states whose column is missing, empty when all exist.
        """

    @abstractmethod
    async def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Union[BoardItem, Degradation]:
        """Create one item, unless one whose title starts with the roadmap id exists.

        Args:
            kind (BoardItemKind): The kind of item.
            roadmap_id (str): The roadmap id.
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.
            milestone (Optional[str]): The milestone, if any.

        Returns:
            Union[BoardItem, Degradation]: The item, the existing one when there is one.

        Raises:
            SEProjectToolRefusedError: When the tool refuses the item.
            SEProjectToolRateLimitedError: When the tool limits the rate.
        """

    @abstractmethod
    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        """Update one item, keeping the labels and the assignee a person added.

        Args:
            tool_id (str): The id of the item in the tool.
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.

        Returns:
            Union[BoardItem, Degradation]: The item.

        Raises:
            SEProjectToolRefusedError: When the tool refuses the update.
        """

    @abstractmethod
    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Read one item.

        Args:
            tool_id (str): The id of the item in the tool.

        Returns:
            Union[BoardItem, Degradation]: The item.

        Raises:
            SEProjectToolRefusedError: When the item is not found.
        """

    async def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]:
        """Read the account that holds one item.

        Args:
            tool_id (str): The id of the item in the tool.

        Returns:
            Union[Optional[ToolAccount], Degradation]: The assignee, ``None`` when the item has none, or the
                degradation of the read.

        Raises:
            SEProjectToolError: What ``read_item`` raises.
        """
        item = await self.read_item(tool_id)
        if isinstance(item, Degradation):
            self.logger.debug("%s has no readable assignee for %s.", self.ID, tool_id)
            return item
        self.logger.debug("Read the assignee of %s from %s.", tool_id, self.ID)
        return item.assignee

    async def comment(self, tool_id: str, body: str) -> Optional[Degradation]:
        """Write one comment on one item.

        Args:
            tool_id (str): The id of the item in the tool.
            body (str): The text of the comment.

        Returns:
            Optional[Degradation]: ``None`` once the comment is written, a degradation when the adapter cannot
                write one.

        Notes:
            - Optional: this default degrades, and an adapter that writes comments overrides it.
            - An override raises an ``SEProjectToolError`` on a failed call.
        """
        return self._degrade(
            "comment", "The adapter cannot write a comment on an item", "Write the comment on the item by hand"
        )

    async def comments(self, tool_id: str) -> Union[List[str], Degradation]:
        """Read the comments of one item.

        Args:
            tool_id (str): The id of the item in the tool.

        Returns:
            Union[List[str], Degradation]: The bodies of the comments, oldest first, or a degradation when the
                adapter cannot read them.

        Notes:
            - Optional: this default degrades, and an adapter that reads comments overrides it.
            - An override raises an ``SEProjectToolError`` on a failed call.
        """
        return self._degrade(
            "comments", "The adapter cannot read the comments of an item", "Read the comments of the item by hand"
        )

    @abstractmethod
    async def list_items(self) -> List[BoardItem]:
        """List the items of the board.

        Returns:
            List[BoardItem]: The items.

        Raises:
            SEProjectToolUnreachableError: When the tool cannot be reached.
        """

    @abstractmethod
    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        """Link two items, with the closest equivalent when the tool has no such link.

        Args:
            kind (LinkKind): The kind of link.
            from_id (str): The id of the item the link starts from.
            to_id (str): The id of the item the link points to.

        Returns:
            Union[ItemLink, Degradation]: The link, with ``exact`` false for the closest equivalent.
        """

    @abstractmethod
    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        """Move one item to the column of a state, using only the mapping and keeping the assignee.

        Args:
            tool_id (str): The id of the item in the tool.
            state (TicketState): The state to move to.

        Returns:
            Union[BoardItem, Degradation]: The item.

        Raises:
            SEProjectToolColumnError: When the column of the state does not exist.
            SEProjectToolTransitionError: When the tool refuses the transition.
            SEProjectToolUnreachableError: When the tool cannot be reached.
        """

    @abstractmethod
    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Close one item, keeping the assignee.

        Args:
            tool_id (str): The id of the item in the tool.

        Returns:
            Union[BoardItem, Degradation]: The item.

        Raises:
            SEProjectToolRefusedError: When the tool refuses to close it.
        """

    @abstractmethod
    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Create a milestone unless it exists.

        Args:
            name (str): The name of the milestone.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation when the tool has no milestones.
        """

    @abstractmethod
    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Close a milestone.

        Args:
            name (str): The name of the milestone.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation when the tool has no milestones.
        """

    @abstractmethod
    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Create the labels that do not exist.

        Args:
            labels (List[str]): The labels.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation when the tool has no labels.

        Raises:
            SEProjectToolRefusedError: When the tool refuses a label.
        """

    @abstractmethod
    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        """Assign one item to an account.

        Args:
            tool_id (str): The id of the item in the tool.
            account (ToolAccount): The account to assign.

        Returns:
            Union[BoardItem, Degradation]: The item, the same one when the account holds it already.

        Raises:
            SEProjectToolClaimedError: When another account holds the item, naming its display name and id.
        """

    @abstractmethod
    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Remove the assignee of one item.

        Args:
            tool_id (str): The id of the item in the tool.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation when the tool has no assignees.

        Raises:
            SEProjectToolRefusedError: When the tool refuses.
        """

    @abstractmethod
    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Find the account of a handle.

        Args:
            handle (str): The handle of the account.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when there is none.
        """

    @abstractmethod
    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Remove one label from one item.

        Args:
            tool_id (str): The id of the item in the tool.
            label (str): The label to remove.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation when the tool has no labels.

        Raises:
            SEProjectToolRefusedError: When the tool refuses.
        """

    @abstractmethod
    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        """File one issue, where one fingerprint gives one issue.

        Args:
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.
            fingerprint (str): The fingerprint that makes the filing idempotent.
            kind (FiledIssueKind): The kind of issue.

        Returns:
            Union[FiledIssue, Degradation]: The issue, the existing one for a known fingerprint.

        Raises:
            SEProjectToolRefusedError: When the tool refuses the issue.
            SEProjectToolRateLimitedError: When the tool limits the rate.
        """
