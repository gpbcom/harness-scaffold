from __future__ import annotations

# Standard library imports
import logging
import os
from logging import Logger, getLogger
from typing import ClassVar, List, Mapping, Optional, Sequence, Union

# Third-party imports
import keyring
from keyring.backend import KeyringBackend
from keyring.errors import KeyringError, PasswordDeleteError

# First-party imports
from hscaffold.core.credential.exception import (
    SECredentialEmptyError,
    SECredentialKeyringError,
    SECredentialMissingError,
    SECredentialUnusableError,
)
from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.core.terminal.log.setup import LogSetup
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.core.credential.enums import CredentialName, CredentialSource
from hscaffold.model.core.credential.token.exception import SECredentialTokenInvalidValue
from hscaffold.model.core.credential.token.token import CredentialToken


class CredentialStore:
    """Reads, stores, removes and prints credential tokens, the environment first, then the keyring.

    Attributes:
        SERVICE (ClassVar[str]): The keyring service, the username being the credential name or an entry's key.
        SET_COMMAND (ClassVar[str]): The command that stores a token.
        STORED (ClassVar[str]): The line printed once a token is stored.
        SHOWN (ClassVar[str]): The line printed to show a token, masked, with its source.
        REMOVED (ClassVar[str]): The line printed once a token is removed.
        NOTHING_TO_REMOVE (ClassVar[str]): The line printed when there was no token to remove.
        environment (Mapping[str, str]): The environment variables.
        backend (Optional[KeyringBackend]): The keyring, resolved at the first keyring call when ``None``.
        masks (Optional[Sequence[SecretMask]]): The masks given, or ``None`` for those of the log handlers.
        console (TerminalConsole): The console the lines are printed on.
        logger (Logger): Logger of the store.

    Notes:
        - **A token is never logged, never written
          to a file and always registered with the masks.**
    """

    SERVICE: ClassVar[str] = "hscaffold"
    SET_COMMAND: ClassVar[str] = "hscaffold credentials set"
    STORED: ClassVar[str] = "Stored the {name} token in the keyring."
    SHOWN: ClassVar[str] = "{name}: {masked}, from the {source}. Variable: {variable}."
    REMOVED: ClassVar[str] = "Removed the {name} token from the keyring."
    NOTHING_TO_REMOVE: ClassVar[str] = "No {name} token in the keyring: nothing to remove."

    def __init__(
        self,
        environment: Optional[Mapping[str, str]] = None,
        backend: Optional[KeyringBackend] = None,
        masks: Optional[Sequence[SecretMask]] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the store.

        Args:
            environment (Optional[Mapping[str, str]]): The variables to read, ``os.environ`` when ``None``.
            backend (Optional[KeyringBackend]): The keyring, ``keyring.get_keyring()`` at first use when ``None``.
            masks (Optional[Sequence[SecretMask]]): The masks, those of the ``hscaffold`` handlers when ``None``.
            console (Optional[TerminalConsole]): The console to print on, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.environment: Mapping[str, str] = environment if environment is not None else os.environ
        self.backend = backend
        self.masks = masks
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _backend(self) -> KeyringBackend:
        """Return the keyring, resolving it the first time it is needed.

        Returns:
            KeyringBackend: The keyring given, or the one of ``keyring.get_keyring()``.
        """
        if self.backend is None:
            self.logger.debug("Resolving the keyring.")
            self.backend = keyring.get_keyring()
        return self.backend

    def _masks(self) -> List[SecretMask]:
        """Return the masks to register a token with.

        Returns:
            List[SecretMask]: The masks given, or the ``SecretMask`` filters of the ``hscaffold`` handlers.
        """
        if self.masks is not None:
            return list(self.masks)
        found: List[SecretMask] = []
        for handler in logging.getLogger(LogSetup.LOGGER_NAME).handlers:
            found.extend(item for item in handler.filters if isinstance(item, SecretMask))
        self.logger.debug("Found %d masks on the handlers.", len(found))
        return found

    def _register(self, value: str) -> None:
        """Register a token with every mask.

        Args:
            value (str): The token.
        """
        for mask in self._masks():
            mask.register(value)

    def _keyring_failure(
        self, name: Union[CredentialName, str], error: KeyringError, verb: str
    ) -> SECredentialKeyringError:
        """Build the error of a keyring that is unavailable or failed.

        Args:
            name (Union[CredentialName, str]): The credential, or the key of a keyring entry that is no token.
            error (KeyringError): The failure of the keyring.
            verb (str): What was attempted, such as ``read``.

        Returns:
            SECredentialKeyringError: The error to raise.
        """
        if isinstance(name, CredentialName):
            variable = CredentialToken.variable_of(name)
            subject = f"the {name.value} token"
            action = f"Run {self.SET_COMMAND} {name.value} on a machine with a keyring, or set {variable}."
        else:
            subject = f"the entry {name}"
            action = f"Store the entry {name} of the service {self.SERVICE} on a machine with a keyring."
        self.logger.debug("Building the keyring error of %s.", subject)
        return SECredentialKeyringError(
            f"The keyring cannot be used to {verb} {subject} ({type(error).__name__}).",  # noqa: E501
            action,
        )

    def _token(self, name: CredentialName, source: CredentialSource, value: str) -> CredentialToken:
        """Build one token, refusing one that cannot be sent in a request.

        Args:
            name (CredentialName): The credential.
            source (CredentialSource): Where the token is read from, or stored.
            value (str): The stripped token.

        Returns:
            CredentialToken: The token.

        Raises:
            SECredentialUnusableError: If the token holds a line break, a control or a non-ASCII character.
        """
        try:
            return CredentialToken(name=name, source=source, value=value)  # type: ignore[arg-type]
        except SECredentialTokenInvalidValue as error:
            variable = CredentialToken.variable_of(name)
            self.logger.error("The %s token of the %s holds an unusable character.", name.value, source.value)
            raise SECredentialUnusableError(
                f"The {name.value} token of the {source.value} holds a line break or a character that is not printable ASCII.",  # noqa: E501
                f"Run {self.SET_COMMAND} {name.value}, or set {variable}, with the token on one line.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def read_token(self, name: CredentialName) -> CredentialToken:
        """Read one token, from its variable first, then from the keyring.

        Args:
            name (CredentialName): The credential.

        Returns:
            CredentialToken: The token and the source it came from.

        Raises:
            SECredentialMissingError: If neither the variable nor the keyring holds it.
            SECredentialUnusableError: If the token holds a line break, a control or a non-ASCII character.
            SECredentialKeyringError: If the keyring is unavailable or fails.
        """
        variable = CredentialToken.variable_of(name)
        raw = self.environment.get(variable)
        if raw is not None and raw.strip():
            self._register(raw.strip())
            self.logger.info("Read the %s token from the environment variable %s.", name.value, variable)
            return self._token(name, CredentialSource.ENVIRONMENT, raw.strip())
        if raw is not None:
            self.logger.warning("The variable %s is empty: reading the keyring instead.", variable)
        else:
            self.logger.debug("The variable %s is not set: reading the keyring.", variable)
        try:
            stored = self._backend().get_password(self.SERVICE, name.value)
        except KeyringError as error:
            self.logger.error("The keyring cannot be used to read the %s token: %s.", name.value, type(error).__name__)
            raise self._keyring_failure(name, error, "read") from error
        if stored is None or not stored.strip():
            self.logger.error("No %s token in %s nor in the keyring.", name.value, variable)
            raise SECredentialMissingError(
                f"No {name.value} token in {variable} nor in the keyring.",  # noqa: E501
                f"Run {self.SET_COMMAND} {name.value}, or set {variable}.",
            )
        self._register(stored.strip())
        self.logger.info("Read the %s token from the keyring.", name.value)
        return self._token(name, CredentialSource.KEYRING, stored.strip())

    def read_entry(self, key: str) -> str:
        """Read one keyring entry that ``harness.yaml`` names by a ``url-key``, such as a webhook's address.

        Args:
            key (str): The username of the entry, under the service ``SERVICE``.

        Returns:
            str: The stripped value, registered with the masks.

        Raises:
            SECredentialMissingError: If the keyring has no such entry, or a blank one.
            SECredentialKeyringError: If the keyring is unavailable or fails.

        Notes:
            - **The value is a secret: only the key is logged.**
            - No environment variable overrides an entry.
        """
        try:
            stored = self._backend().get_password(self.SERVICE, key)
        except KeyringError as error:
            self.logger.error("The keyring cannot be used to read the entry %s: %s.", key, type(error).__name__)
            raise self._keyring_failure(key, error, "read") from error
        if stored is None or not stored.strip():
            self.logger.error("No entry %s in the keyring.", key)
            raise SECredentialMissingError(
                f"No entry {key} in the keyring.",  # noqa: E501
                f"Store its value in the keyring, under the service {self.SERVICE} and the username {key}.",
            )
        value = stored.strip()
        self._register(value)
        self.logger.info("Read the entry %s from the keyring.", key)
        return value

    def save_token(self, name: CredentialName, token: str) -> None:
        """Store one token in the keyring.

        Args:
            name (CredentialName): The credential.
            token (str): The token, stripped before it is stored.

        Raises:
            SECredentialEmptyError: If the token is empty or whitespace-only.
            SECredentialUnusableError: If the token holds a line break, a control or a non-ASCII character.
            SECredentialKeyringError: If the keyring is unavailable or fails.
        """
        variable = CredentialToken.variable_of(name)
        value = token.strip()
        if not value:
            self.logger.error("The %s token to store is empty.", name.value)
            raise SECredentialEmptyError(
                f"The {name.value} token to store is empty.",  # noqa: E501
                f"Run {self.SET_COMMAND} {name.value} with a token, or set {variable}.",
            )
        self._register(value)
        self._token(name, CredentialSource.KEYRING, value)
        try:
            self._backend().set_password(self.SERVICE, name.value, value)
        except KeyringError as error:
            self.logger.error("The keyring cannot be used to store the %s token: %s.", name.value, type(error).__name__)
            raise self._keyring_failure(name, error, "store") from error
        self.logger.info("Stored the %s token in the keyring.", name.value)

    def delete_token(self, name: CredentialName) -> bool:
        """Remove one token from the keyring, leaving its variable alone.

        Args:
            name (CredentialName): The credential.

        Returns:
            bool: ``True`` when the entry was removed, ``False`` when there was none.

        Raises:
            SECredentialKeyringError: If the keyring is unavailable or fails.
        """
        try:
            self._backend().delete_password(self.SERVICE, name.value)
        except PasswordDeleteError:
            self.logger.debug("No %s token in the keyring: nothing to remove.", name.value)
            return False
        except KeyringError as error:
            self.logger.error(
                "The keyring cannot be used to remove the %s token: %s.", name.value, type(error).__name__
            )
            raise self._keyring_failure(name, error, "remove") from error
        self.logger.info("Removed the %s token from the keyring.", name.value)
        return True

    def set_token(self, name: CredentialName, token: str) -> None:
        """Store one token in the keyring and print that it was stored.

        Args:
            name (CredentialName): The credential.
            token (str): The token, never printed.

        Raises:
            SECredentialEmptyError: If the token is empty or whitespace-only.
            SECredentialUnusableError: If the token holds a line break, a control or a non-ASCII character.
            SECredentialKeyringError: If the keyring is unavailable or fails.
        """
        self.logger.debug("Setting the %s token.", name.value)
        self.save_token(name, token)
        self.console.line(LineKind.DONE, self.STORED.format(name=name.value))
        self.logger.info("Set the %s token.", name.value)

    def show_token(self, name: CredentialName) -> None:
        """Print one token masked, with its source and its variable.

        Args:
            name (CredentialName): The credential.

        Raises:
            SECredentialMissingError: If neither the variable nor the keyring holds it.
            SECredentialUnusableError: If the token holds a line break, a control or a non-ASCII character.
            SECredentialKeyringError: If the keyring is unavailable or fails.
        """
        self.logger.debug("Showing the %s token.", name.value)
        token = self.read_token(name)
        self.console.line(
            LineKind.INFORMATION,
            self.SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable),
        )
        self.logger.info("Showed the %s token, from the %s.", name.value, token.source.value)

    def remove_token(self, name: CredentialName) -> None:
        """Remove one token from the keyring and print what happened.

        Args:
            name (CredentialName): The credential.

        Raises:
            SECredentialKeyringError: If the keyring is unavailable or fails.
        """
        self.logger.debug("Removing the %s token.", name.value)
        if self.delete_token(name):
            self.console.line(LineKind.DONE, self.REMOVED.format(name=name.value))
        else:
            self.console.line(LineKind.SKIPPED, self.NOTHING_TO_REMOVE.format(name=name.value))
        self.logger.info("Finished removing the %s token.", name.value)
