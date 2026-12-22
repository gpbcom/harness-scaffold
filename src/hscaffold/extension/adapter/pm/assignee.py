from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class ItemAssignee(ABC):
    """The assignee logic every adapter shares.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, set by each subclass.
        logger (Logger): Logger of the class.
    """

    ADAPTER_ID: ClassVar[str]

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the helper.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]:
        """Read the account that holds one raw issue of the tool.

        Args:
            issue (Dict[str, JsonValue]): The raw issue.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when the issue has no assignee.
        """

    def check(self, operation: str, tool_id: str, holder: Optional[ToolAccount], account: ToolAccount) -> bool:
        """Check whether an account may take one item.

        Args:
            operation (str): The operation that checks.
            tool_id (str): The id of the item in the tool.
            holder (Optional[ToolAccount]): The account that holds the item, ``None`` when it is free.
            account (ToolAccount): The account that wants it.

        Returns:
            bool: ``True`` when the account holds the item already, ``False`` when it is free.

        Raises:
            SEProjectToolClaimedError: When another account holds the item.
        """
        if holder is None:
            self.logger.debug("%s is free on %s.", tool_id, self.ADAPTER_ID)
            return False
        if holder.id == account.id:
            self.logger.debug("%s is held already by %s on %s.", tool_id, holder.id, self.ADAPTER_ID)
            return True
        cause = f"{tool_id} is held by {holder.display_name} ({holder.id})."
        action = "Ask the holder to hand it over or release it."
        self.logger.error("%s failed %s: %s", self.ADAPTER_ID, operation, cause)
        raise SEProjectToolClaimedError(self.ADAPTER_ID, operation, cause, action)
