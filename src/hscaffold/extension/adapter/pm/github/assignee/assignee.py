from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.assignee import ItemAssignee
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class GitHubAssignee(ItemAssignee):
    """The assignee logic of GitHub Projects.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the GitHub Projects adapter.
        logger (Logger): Logger of the class.
    """

    ADAPTER_ID: ClassVar[str] = "github-projects"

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
        """Read the account that holds one raw GitHub issue.

        Args:
            issue (Dict[str, JsonValue]): The raw issue, with ``assignees.nodes``.

        Returns:
            Optional[ToolAccount]: The first assignee, its display name the name else the login, or ``None``.
        """
        assignees = issue.get("assignees")
        nodes: List[JsonValue] = []
        if isinstance(assignees, dict):
            listed = assignees.get("nodes")
            nodes = listed if isinstance(listed, list) else []
        first = nodes[0] if nodes else None
        if not isinstance(first, dict):
            self.logger.debug("The issue has no assignee.")
            return None
        identifier = first.get("id")
        name = first.get("name")
        login = first.get("login")
        shown = name if isinstance(name, str) and name else login
        account = ToolAccount(
            id=identifier if isinstance(identifier, str) else "", display_name=shown if isinstance(shown, str) else ""
        )
        self.logger.debug("Read the holder %s.", account.id)
        return account
