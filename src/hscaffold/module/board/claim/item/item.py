from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.team.person.person import TeamPerson
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError, SEProjectToolError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.board.claim.exception import (
    SEClaimAccountMissing,
    SEClaimItemMissing,
    SEClaimNoAssignee,
    SEClaimRaced,
    SEClaimToolUnreachable,
)


class ClaimItem:
    """Read and write the assignee of a ticket's board item, only through the adapter (UC-F9-03).

    Attributes:
        tool (ProjectToolAdapter): The project tool adapter.
        board (BoardFile): The tracked board file, which holds the tool id of each ticket.
        logger (Logger): Logger instance.

    Notes:
        - Each write is read back, so that a race is seen.
        - No email and no token is logged.
    """

    def __init__(self, tool: ProjectToolAdapter, board: BoardFile, logger: Optional[Logger] = None) -> None:
        """Create the item handle.

        Args:
            tool (ProjectToolAdapter): The project tool adapter.
            board (BoardFile): The tracked board file.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.tool = tool
        self.board = board
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _tool_id(self, item: BoardItem) -> str:
        """Return the tool id of an item.

        Args:
            item (BoardItem): The item.

        Returns:
            str: The tool id.

        Raises:
            SEClaimItemMissing: If the item has no tool id.
        """
        if item.tool_id is None:
            self.logger.error("The item %s has no tool id.", item.roadmap_id)
            raise SEClaimItemMissing(
                f"The item {item.roadmap_id} has no tool id.",
                "Run the board creation to add the ticket.",
            )
        return item.tool_id

    ############################
    # Publicly Exposed Methods #
    ############################

    async def read(self, ticket_id: str) -> BoardItem:
        """Read the board item of a ticket through the adapter.

        Args:
            ticket_id (str): The roadmap id of the ticket.

        Returns:
            BoardItem: The item.

        Raises:
            SEClaimItemMissing: If the board has no record or no tool id for the ticket.
            SEClaimNoAssignee: If the tool cannot read the item.
            SEClaimToolUnreachable: If the tool fails.
        """
        records = [record for record in self.board.read().items if record.roadmap_id == ticket_id]
        if not records or records[0].tool_id is None:
            self.logger.error("The board has no tool id for %s.", ticket_id)
            raise SEClaimItemMissing(
                f"The board has no item for {ticket_id}.",
                "Run the board creation to add the ticket.",
            )
        try:
            item = await self.tool.read_item(records[0].tool_id)
            holder = await self.tool.assignee(records[0].tool_id)
        except SEProjectToolError as error:
            self.logger.error("The tool failed %s: %s.", "reading the item", type(error).__name__)
            raise SEClaimToolUnreachable(
                "The project tool failed reading the item.",
                "Check the connection and the access of the tool, then try again.",
            ) from error
        if isinstance(item, Degradation) or isinstance(holder, Degradation):
            self.logger.error("The tool has no assignee for %s.", ticket_id)
            raise SEClaimNoAssignee(
                "The project tool cannot hold an assignee.",
                "Use a tool with assignees, or claim by hand.",
            )
        self.logger.debug("Read the item of %s.", ticket_id)
        return item

    async def account_of(self, person: TeamPerson) -> ToolAccount:
        """Find the account of a person on the tool.

        Args:
            person (TeamPerson): The person.

        Returns:
            ToolAccount: The account of the tool account, else of the git account.

        Raises:
            SEClaimAccountMissing: If the tool knows no account for the person.
        """
        account = await self.tool.find_account(person.pm_account or person.git_account)
        if account is None:
            self.logger.error("The tool has no account for the person %s.", person.id)
            raise SEClaimAccountMissing(
                f"The person {person.id!r} has no account on the project tool.",
                "Give the person a pm-account in team.people.",
            )
        self.logger.debug("Found the account of the person %s.", person.id)
        return account

    async def assign(self, item: BoardItem, account: ToolAccount) -> BoardItem:
        """Assign an item to an account, then read it back.

        Args:
            item (BoardItem): The item.
            account (ToolAccount): The account.

        Returns:
            BoardItem: The item that ``assign`` returned.

        Raises:
            SEProjectToolClaimedError: If another account holds the item, unchanged.
            SEClaimNoAssignee: If the tool cannot assign.
            SEClaimToolUnreachable: If the tool fails.
            SEClaimRaced: If the read back is of another account.
        """
        try:
            assigned = await self.tool.assign(self._tool_id(item), account)
            if isinstance(assigned, Degradation):
                self.logger.error("The tool has no assignee for %s.", item.roadmap_id)
                raise SEClaimNoAssignee(
                    "The project tool cannot hold an assignee.",
                    "Use a tool with assignees, or claim by hand.",
                )
            holder = await self.tool.assignee(self._tool_id(item))
        except SEProjectToolClaimedError:
            self.logger.error("Another account holds %s.", item.roadmap_id)
            raise
        except SEProjectToolError as error:
            self.logger.error("The tool failed %s: %s.", "assigning the item", type(error).__name__)
            raise SEClaimToolUnreachable(
                "The project tool failed assigning the item.",
                "Check the connection and the access of the tool, then try again.",
            ) from error
        if isinstance(holder, Degradation):
            self.logger.error("The tool has no assignee for %s.", item.roadmap_id)
            raise SEClaimNoAssignee(
                "The project tool cannot hold an assignee.",
                "Use a tool with assignees, or claim by hand.",
            )
        if holder is None or holder.id != account.id:
            self.logger.error("Another account won the claim of %s.", item.roadmap_id)
            raise SEClaimRaced(
                f"Another account claimed {item.roadmap_id} at the same time.",
                "Read the claim again, then ask the holder for a hand-over.",
            )
        self.logger.info("Assigned %s.", item.roadmap_id)
        return assigned

    async def unassign(self, item: BoardItem) -> None:
        """Remove the assignee of an item.

        Args:
            item (BoardItem): The item.

        Raises:
            SEClaimNoAssignee: If the tool cannot unassign.
            SEClaimToolUnreachable: If the tool fails.
        """
        try:
            result = await self.tool.unassign(self._tool_id(item))
        except SEProjectToolError as error:
            self.logger.error("The tool failed %s: %s.", "removing the assignee", type(error).__name__)
            raise SEClaimToolUnreachable(
                "The project tool failed removing the assignee.",
                "Check the connection and the access of the tool, then try again.",
            ) from error
        if isinstance(result, Degradation):
            self.logger.error("The tool has no assignee for %s.", item.roadmap_id)
            raise SEClaimNoAssignee(
                "The project tool cannot hold an assignee.",
                "Use a tool with assignees, or claim by hand.",
            )
        self.logger.info("Unassigned %s.", item.roadmap_id)
