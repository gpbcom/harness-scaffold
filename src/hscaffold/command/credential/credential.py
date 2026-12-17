from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.model.core.credential.enums import CredentialName


class CredentialsCommand:
    """Command class of ``hscaffold credentials``, which holds no logic and calls the credential store.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        SET_HELP (str): Help of ``credentials set``.
        SHOW_HELP (str): Help of ``credentials show``.
        REMOVE_HELP (str): Help of ``credentials remove``.
        NAME_HELP (str): Help of the credential name argument.
        TOKEN_QUESTION (str): Question that asks for the token, whose answer is never echoed.
        store (CredentialStore): Store of the credentials.
        logger (Logger): Logger instance.

    Notes:
        - Usage: ``hscaffold credentials set|show|remove NAME``, with NAME one of bitbucket, github, gitlab, jira.
        - ``set`` asks for the token with no echo: it is never an option or an argument.
        - ``show`` prints the token masked, with its source and its variable.
        - ``remove`` run twice does nothing the second time.
        - Exit codes: 0 on success, 1 for a credential error, 2 for an unknown name or an empty token.
    """

    NAME: ClassVar[str] = "credentials"
    HELP: ClassVar[str] = "Store, show and remove the tokens of the tools, in the keyring of the system."
    SET_HELP: ClassVar[str] = "Ask for a token, with no echo, and store it in the keyring."
    SHOW_HELP: ClassVar[str] = "Show a token masked, with its source and its variable."
    REMOVE_HELP: ClassVar[str] = "Remove a token from the keyring."
    NAME_HELP: ClassVar[str] = "Name of the credential."
    TOKEN_QUESTION: ClassVar[str] = "Token"

    def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            store (Optional[CredentialStore]): Store of the credentials, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.store = store or CredentialStore()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def register(self, app: typer.Typer) -> None:
        """Add the ``credentials`` group, with its three sub-commands, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="set", help=self.SET_HELP)(self.set_credential)
        group.command(name="show", help=self.SHOW_HELP)(self.show_credential)
        group.command(name="remove", help=self.REMOVE_HELP)(self.remove_credential)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def set_credential(
        self,
        name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)],
    ) -> None:
        """Ask for a token with no echo and store it in the keyring.

        Args:
            name (CredentialName): Name of the credential.
        """
        self.logger.debug("Credentials set, name %s.", name.value)
        self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True))

    def show_credential(
        self,
        name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)],
    ) -> None:
        """Show a token masked, with its source and its variable.

        Args:
            name (CredentialName): Name of the credential.
        """
        self.logger.debug("Credentials show, name %s.", name.value)
        self.store.show_token(name)

    def remove_credential(
        self,
        name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)],
    ) -> None:
        """Remove a token from the keyring.

        Args:
            name (CredentialName): Name of the credential.
        """
        self.logger.debug("Credentials remove, name %s.", name.value)
        self.store.remove_token(name)
