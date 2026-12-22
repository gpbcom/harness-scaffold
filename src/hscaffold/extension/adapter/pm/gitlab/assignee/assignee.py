from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.assignee import ItemAssignee
from hscaffold.extension.adapter.pm.gitlab.reader.reader import GitLabIssueReader
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class GitLabAssignee(ItemAssignee):
    """The assignee logic of GitLab issues.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the GitLab adapter, ``gitlab``.
        reader (GitLabIssueReader): Reads a GitLab user as an account.
        logger (Logger): Logger of the class.

    Notes:
        - **Neither a token nor an email is read or logged**: only the username and the name of a user are.
    """

    ADAPTER_ID: ClassVar[str] = "gitlab"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the helper.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.reader = GitLabIssueReader()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]:
        """Read the account that holds one raw GitLab issue.

        Args:
            issue (Dict[str, JsonValue]): The raw issue.

        Returns:
            Optional[ToolAccount]: The first of ``assignees``, else ``assignee``, ``None`` when there is none.
        """
        assignees = issue.get("assignees")
        if isinstance(assignees, list) and assignees:
            account = self.reader.account_of(assignees[0])
            self.logger.debug("The first assignee of the issue is %s.", account.id if account else None)
            return account
        account = self.reader.account_of(issue.get("assignee"))
        self.logger.debug("The assignee of the issue is %s.", account.id if account else None)
        return account
