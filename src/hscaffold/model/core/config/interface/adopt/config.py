from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Set, Union
from urllib.parse import urlsplit

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.interface.adopt.account.config import AccountConfig
from hscaffold.model.core.config.interface.adopt.exception import (
    SEAdoptConfigInvalidAccounts,
    SEAdoptConfigInvalidBaseUrl,
    SEAdoptConfigInvalidMaxScreens,
    SEAdoptConfigInvalidStartCommand,
    SEAdoptConfigInvalidStartTimeoutS,
)


class AdoptConfig(HarnessSection):
    """The ``gui.adopt`` section of harness.yaml, which says how to find the screens of a running application.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``gui.adopt``.
        SCREENS_MIN (ClassVar[int]): The least value of ``max_screens``.
        START_TIMEOUT_S_MIN (ClassVar[int]): The least value of ``start_timeout_s``.
        start_command (Optional[str]): The command that starts the application, under ``start-command``.
        base_url (Optional[str]): The address of the application, under ``base-url``.
        accounts (List[AccountConfig]): The accounts to sign in with, each name once.
        max_screens (int): The most screens to find, under ``max-screens``.
        start_timeout_s (int): The seconds the application may take to start, under ``start-timeout-s``.
    """

    SECTION: ClassVar[str] = "gui.adopt"
    SCREENS_MIN: ClassVar[int] = 1
    START_TIMEOUT_S_MIN: ClassVar[int] = 1

    start_command: Optional[str] = Field(default=None, description="The command that starts the application.")
    base_url: Optional[str] = Field(default=None, description="The address of the application.")
    accounts: List[AccountConfig] = Field(default_factory=list, description="The accounts to sign in with.")
    max_screens: int = Field(default=50, description="The most screens to find.")
    start_timeout_s: int = Field(default=120, description="The seconds the application may take to start.")

    @field_validator("start_command", mode="before")
    def validate_start_command(cls, value: JsonValue) -> Optional[str]:
        """Check that the start command is a non-empty string.

        Args:
            value (JsonValue): The raw command, or None.

        Returns:
            Optional[str]: The stripped command, or None.

        Raises:
            SEAdoptConfigInvalidStartCommand: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEAdoptConfigInvalidStartCommand(
            f"Invalid gui.adopt.start-command: {value!r}.",
            "Must be a non-empty command line.",
        )

    @field_validator("base_url", mode="before")
    def validate_base_url(cls, value: JsonValue) -> Optional[str]:
        """Check that the address is an http or https one that names a host.

        Args:
            value (JsonValue): The raw address, or None.

        Returns:
            Optional[str]: The stripped address without its trailing slashes, or None.

        Raises:
            SEAdoptConfigInvalidBaseUrl: If it is not such an address, or holds a user name or a password.

        Notes:
            - **An address holding ``@`` is never quoted**, as it may carry a password.
        """
        if value is None:
            return None
        action = "Must be an http:// or https:// address with a host and no user name, such as http://localhost:3000."
        if isinstance(value, str) and not any(character.isspace() for character in value.strip()):
            address = value.strip().rstrip("/")
            try:
                parts = urlsplit(address)
                named = bool(parts.hostname) and parts.port != 0
            except ValueError:
                named = False
            if named and parts.scheme in ("http", "https") and "@" not in parts.netloc:
                return address
        shown = "it holds '@'" if isinstance(value, str) and "@" in value else repr(value)
        raise SEAdoptConfigInvalidBaseUrl(f"Invalid gui.adopt.base-url: {shown}.", action)

    @field_validator("accounts", mode="before")
    def validate_accounts(cls, value: Union[JsonValue, List[AccountConfig]]) -> List[Union[JsonValue, AccountConfig]]:
        """Check that the accounts are a list of mappings with distinct names, and give ``None`` the default.

        Args:
            value (Union[JsonValue, List[AccountConfig]]): The raw accounts.

        Returns:
            List[Union[JsonValue, AccountConfig]]: A new list of the items, or an empty list for ``None``.

        Raises:
            SEAdoptConfigInvalidAccounts: If the value is not a list of accounts, or two accounts share a name.

        Notes:
            - **An item is never quoted**, as it may hold a credential written by mistake.
        """
        if value is None:
            return []
        action = "Must be a list of accounts, each a mapping with a name and a credential-key, and each name once."
        if not isinstance(value, list):
            raise SEAdoptConfigInvalidAccounts(f"Invalid gui.adopt.accounts: a {type(value).__name__}.", action)
        items: List[Union[JsonValue, AccountConfig]] = []
        seen: Set[str] = set()
        for item in value:
            if not isinstance(item, (dict, AccountConfig)):
                raise SEAdoptConfigInvalidAccounts(
                    f"Invalid gui.adopt.accounts: an item that is a {type(item).__name__}.", action
                )
            name = item.name if isinstance(item, AccountConfig) else item.get("name")
            if isinstance(name, str):
                if name.strip() in seen:
                    raise SEAdoptConfigInvalidAccounts(
                        f"Invalid gui.adopt.accounts: the name {name.strip()!r} is listed twice.", action
                    )
                seen.add(name.strip())
            items.append(item)
        return items

    @field_validator("max_screens", mode="before")
    def validate_max_screens(cls, value: JsonValue) -> JsonValue:
        """Check that the most screens is a whole number, not a boolean, and give ``None`` the default.

        Args:
            value (JsonValue): The raw number.

        Returns:
            JsonValue: The number, or the default for ``None``.

        Raises:
            SEAdoptConfigInvalidMaxScreens: If the value is not a whole number of at least ``SCREENS_MIN``.
        """
        if value is None:
            return cls.model_fields["max_screens"].default
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.SCREENS_MIN:
            return value
        raise SEAdoptConfigInvalidMaxScreens(
            f"Invalid gui.adopt.max-screens: {value!r}.",
            f"Must be a whole number, at least {cls.SCREENS_MIN}.",
        )

    @field_validator("start_timeout_s", mode="before")
    def validate_start_timeout_s(cls, value: JsonValue) -> JsonValue:
        """Check that the timeout is a whole number of seconds, not a boolean, and give ``None`` the default.

        Args:
            value (JsonValue): The raw timeout.

        Returns:
            JsonValue: The timeout, or the default for ``None``.

        Raises:
            SEAdoptConfigInvalidStartTimeoutS: If the value is not a whole number of at least
                ``START_TIMEOUT_S_MIN``.
        """
        if value is None:
            return cls.model_fields["start_timeout_s"].default
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.START_TIMEOUT_S_MIN:
            return value
        raise SEAdoptConfigInvalidStartTimeoutS(
            f"Invalid gui.adopt.start-timeout-s: {value!r}.",
            f"Must be a whole number of seconds, at least {cls.START_TIMEOUT_S_MIN}.",
        )
