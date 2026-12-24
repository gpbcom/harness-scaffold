from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.extension.adapter.pm.assignee import ItemAssignee
from hscaffold.extension.adapter.pm.gitlab.reader.reader import GitLabIssueReader
from hscaffold.model.extension.adapter.pm.gitlab.user.exception import SEInvalidGitLabUserException
from hscaffold.model.extension.adapter.pm.gitlab.user.user import GitLabUser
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
    # Internal Helpers Methods #
    ############################

    def _account(self, raw: JsonValue) -> Optional[ToolAccount]:
        """Read one raw GitLab user as an account.

        Args:
            raw (JsonValue): The raw user.

        Returns:
            Optional[ToolAccount]: The account, ``None`` for no user or one that the model refuses.
        """
        if raw is None:
            self.logger.debug("The issue names no user.")
            return None
        try:
            user = GitLabUser.model_validate(raw, extra="ignore")
        except (ValidationError, SEInvalidGitLabUserException) as error:
            self.logger.warning("Skipped a GitLab user that could not be read: %s.", type(error).__name__)
            return None
        self.logger.debug("Read the user of an issue.")
        return self.reader.account_of(user)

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
            account = self._account(assignees[0])
            self.logger.debug("The first assignee of the issue is %s.", account.id if account else None)
            return account
        account = self._account(issue.get("assignee"))
        self.logger.debug("The assignee of the issue is %s.", account.id if account else None)
        return account
