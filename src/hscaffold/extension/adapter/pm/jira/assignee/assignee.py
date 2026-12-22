from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.assignee import ItemAssignee
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class JiraAssignee(ItemAssignee):
    """The assignee logic of the Jira adapter.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, ``jira``.
        logger (Logger): Logger of the class.
    """

    ADAPTER_ID: ClassVar[str] = "jira"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the helper.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]:
        """Read the account that holds one raw Jira issue.

        Args:
            issue (Dict[str, JsonValue]): The raw issue.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when the assignee is null or absent.

        Notes:
            - **It never reads or keeps ``emailAddress``.**
        """
        fields = issue.get("fields")
        user = fields.get("assignee") if isinstance(fields, dict) else None
        if not isinstance(user, dict):
            self.logger.debug("The issue has no assignee.")
            return None
        account_id = user.get("accountId")
        display_name = user.get("displayName")
        if not isinstance(account_id, str) or not isinstance(display_name, str):
            self.logger.debug("The assignee holds no account id and display name.")
            return None
        self.logger.debug("Read the holder %s.", account_id)
        return ToolAccount(id=account_id, display_name=display_name)
