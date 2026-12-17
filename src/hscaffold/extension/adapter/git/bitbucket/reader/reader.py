from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional, Tuple
from urllib.parse import quote

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.client.client import BitbucketApi
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.enums import GitAccountKind
from hscaffold.model.extension.adapter.git.exception import SEGitHostNotFoundError


class BitbucketAccounts:
    """Read the account behind the Bitbucket token, look others up and check the token's scopes.

    Attributes:
        NEEDED_SCOPES (ClassVar[Tuple[str, ...]]): The scopes the engine needs.
        api (BitbucketApi): The client of the Bitbucket API.
        logger (Logger): Logger of the class.

    Notes:
        - **The token is never read here, and never appears in an answer.**
    """

    NEEDED_SCOPES: ClassVar[Tuple[str, ...]] = ("account", "pullrequest:write", "repository:admin", "repository:write")

    def __init__(self, api: BitbucketApi, logger: Optional[Logger] = None) -> None:
        """Create the accounts of one client.

        Args:
            api (BitbucketApi): The client of the Bitbucket API.
            logger (Optional[Logger]): The logger, one of the class when ``None``.
        """
        self.api = api
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _account(self, raw: JsonValue) -> GitAccount:
        """Map a Bitbucket user to an account.

        Args:
            raw (JsonValue): The user, as the API answers it.

        Returns:
            GitAccount: The account, a person for the type ``user`` and an automation otherwise.

        Notes:
            - A user with no ``nickname`` is refused by ``GitAccount`` itself.
        """
        user = raw if isinstance(raw, dict) else {}
        kind = GitAccountKind.PERSON if user.get("type") == "user" else GitAccountKind.AUTOMATION
        self.logger.debug("Mapped a Bitbucket user of kind %s.", kind.value)
        fields: Dict[str, JsonValue] = {
            "login": user.get("nickname"),
            "display_name": user.get("display_name"),
            "kind": kind.value,
        }
        return GitAccount.model_validate(fields)

    ############################
    # Publicly Exposed Methods #
    ############################

    def me(self) -> GitAccount:
        """Read the account behind the token.

        Returns:
            GitAccount: The current account.
        """
        account = self._account(self.api.request("current_account", "GET", "/user"))
        self.logger.info("Read the current Bitbucket account.")
        return account

    def look_up(self, handle: str) -> Optional[GitAccount]:
        """Look an account up by its handle.

        Args:
            handle (str): The handle of the account.

        Returns:
            Optional[GitAccount]: The account, ``None`` when Bitbucket does not know it.
        """
        try:
            raw = self.api.request("find_account", "GET", f"/users/{quote(handle, safe='')}")
        except SEGitHostNotFoundError:
            self.logger.debug("No Bitbucket account for the handle asked.")
            return None
        account = self._account(raw)
        self.logger.info("Found a Bitbucket account.")
        return account

    def access(self) -> GitAccess:
        """Check the account and the scopes of the token.

        Returns:
            GitAccess: The account, the scopes the token holds and the scopes needed.
        """
        raw, scopes = self.api.scopes("check_access")
        access = GitAccess(account=self._account(raw), scopes=scopes, needed_scopes=list(self.NEEDED_SCOPES))
        self.logger.info("Checked the Bitbucket access, %d scopes held.", len(scopes))
        return access
