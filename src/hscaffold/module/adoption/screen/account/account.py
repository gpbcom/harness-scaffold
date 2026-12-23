from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from typing import Mapping, Optional, Sequence

# Third-party imports
import keyring
from keyring.errors import KeyringError

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.model.core.config.interface.adopt.account.config import AccountConfig
from hscaffold.module.adoption.screen.exception import SEScreenAccountRefusedError


class ScreenAccounts:
    """The accounts with which the running application is signed in to, and their secrets.

    Attributes:
        accounts (Sequence[AccountConfig]): The accounts of ``gui.adopt.accounts``, in the order written.
        environment (Mapping[str, str]): The environment variables.
        logger (Logger): Logger of the accounts.
    """

    def __init__(
        self,
        accounts: Sequence[AccountConfig],
        environment: Optional[Mapping[str, str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the accounts.

        Args:
            accounts (Sequence[AccountConfig]): The accounts of ``gui.adopt.accounts``.
            environment (Optional[Mapping[str, str]]): The environment variables, those of the process when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.accounts = accounts
        self.environment = os.environ if environment is None else environment
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self) -> None:
        """Refuse any account that is not marked as a test account (BR-F10-06).

        Raises:
            SEScreenAccountRefusedError: For the first account, in the order given, that is not a test account.
        """
        for account in self.accounts:
            if not account.is_test:
                kind = "none" if account.kind is None else account.kind.value
                self.logger.error("The account %s is not a test account, its kind being %s.", account.name, kind)
                raise SEScreenAccountRefusedError(
                    f"The account {account.name!r} is not a test account: its kind is {kind}.",
                    "Give gui.adopt.accounts only test accounts, each marked kind: test.",
                )
        self.logger.info("Checked that the %d accounts are test accounts.", len(self.accounts))

    def secret(self, account: AccountConfig) -> Optional[str]:
        """Resolve the secret of one account, from its variable first, then from the keyring.

        Args:
            account (AccountConfig): The account, whose ``credential_key`` names the variable and the keyring entry.

        Returns:
            Optional[str]: The secret, or ``None`` when it is found nowhere or the keyring fails.

        Notes:
            - **The secret is never logged.**
        """
        value = self.environment.get(account.credential_key)
        if value:
            self.logger.info("Read the secret of the account %s from the environment.", account.name)
            return value
        try:
            stored = keyring.get_password(CredentialStore.SERVICE, account.credential_key)
        except KeyringError as error:
            self.logger.warning(
                "The keyring gave no secret for the account %s: %s.", account.name, type(error).__name__
            )
            return None
        self.logger.debug("Read the keyring for the account %s, found: %s.", account.name, stored is not None)
        return stored
