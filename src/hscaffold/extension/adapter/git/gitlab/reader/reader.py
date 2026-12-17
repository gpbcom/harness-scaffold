from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.enums import GitAccountKind


class GitLabAccountReader:
    """Translate a GitLab user, as the REST API v4 answers it, into a ``GitAccount``.

    Attributes:
        logger (Logger): Logger of the class.

    Notes:
        - **No token key of the answer is ever copied.**
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger, one of the class when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def to_account(self, user: Dict[str, JsonValue]) -> GitAccount:
        """Translate one GitLab user into an account.

        Args:
            user (Dict[str, JsonValue]): The user, as the API answers it.

        Returns:
            GitAccount: The account, an automation for a bot and a person otherwise.
        """
        name = user.get("name")
        display_name = name if isinstance(name, str) and name.strip() else None
        kind = GitAccountKind.AUTOMATION if user.get("bot") is True else GitAccountKind.PERSON
        self.logger.debug("Read a GitLab user of kind %s.", kind.value)
        fields: Dict[str, JsonValue] = {"login": user["username"], "display_name": display_name, "kind": kind.value}
        return GitAccount.model_validate(fields)
