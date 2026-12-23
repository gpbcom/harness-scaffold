from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional, Union

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.interface.adopt.account.enums import AccountKind
from hscaffold.model.core.config.interface.adopt.account.exception import (
    SEAccountConfigInvalidCredentialKey,
    SEAccountConfigInvalidKind,
    SEAccountConfigInvalidName,
    SEAccountConfigInvalidRole,
)


class AccountConfig(HarnessSection):
    """One account of ``gui.adopt.accounts``, with which the running application is signed in to.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``gui.adopt.accounts``.
        NAME_PATTERN (ClassVar[str]): The pattern of an account name.
        name (str): The name of the account.
        role (Optional[str]): The role the account has in the application.
        kind (Optional[AccountKind]): Whether the account is a test one or a real one, ``None`` when not written.
        credential_key (str): The keyring entry or environment variable of the credential, under ``credential-key``.
        is_test (bool): Whether the account is marked as a test account.
    """

    SECTION: ClassVar[str] = "gui.adopt.accounts"
    NAME_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9_.-]*$"

    name: str = Field(description="The name of the account.")
    role: Optional[str] = Field(default=None, description="The role of the account.")
    kind: Optional[AccountKind] = Field(default=None, description="Whether the account is a test or a real one.")
    credential_key: str = Field(description="The keyring entry or environment variable of the credential.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name matches its pattern.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEAccountConfigInvalidName: If the value does not match ``NAME_PATTERN``.
        """
        if isinstance(value, str) and re.match(cls.NAME_PATTERN, value.strip()) is not None:
            return value.strip()
        raise SEAccountConfigInvalidName(
            f"Invalid gui.adopt.accounts.name: {value!r}.",
            "Must be letters, digits, '_', '.' and '-', starting with a letter or a digit.",
        )

    @field_validator("role", mode="before")
    def validate_role(cls, value: JsonValue) -> Optional[str]:
        """Check that the role is a non-empty string.

        Args:
            value (JsonValue): The raw role, or None.

        Returns:
            Optional[str]: The stripped role, or None.

        Raises:
            SEAccountConfigInvalidRole: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEAccountConfigInvalidRole(
            f"Invalid gui.adopt.accounts.role: {value!r}.",
            "Must be a non-empty string.",
        )

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: Union[JsonValue, AccountKind]) -> Optional[AccountKind]:
        """Check the kind of account, keeping ``None`` so that the account can be refused by name later.

        Args:
            value (Union[JsonValue, AccountKind]): The raw kind, or None.

        Returns:
            Optional[AccountKind]: The kind, or None.

        Raises:
            SEAccountConfigInvalidKind: If the value is not a kind of account.
        """
        if value is None:
            return None
        kinds = [kind.value for kind in AccountKind]
        if isinstance(value, str) and value in kinds:
            return AccountKind(value)
        raise SEAccountConfigInvalidKind(
            f"Invalid gui.adopt.accounts.kind: {value!r}.",
            f"Must be one of {', '.join(kinds)}.",
        )

    @field_validator("credential_key", mode="before")
    def validate_credential_key(cls, value: JsonValue) -> str:
        """Check that the credential key is a name without whitespace.

        Args:
            value (JsonValue): The raw credential key.

        Returns:
            str: The stripped credential key.

        Raises:
            SEAccountConfigInvalidCredentialKey: If the value is not a non-empty string without whitespace.

        Notes:
            - **The value is never quoted**, as a secret may have been written where its name belongs.
        """
        if isinstance(value, str) and len(value.split()) == 1:
            return value.strip()
        raise SEAccountConfigInvalidCredentialKey(
            f"Invalid gui.adopt.accounts.credential-key: a {type(value).__name__} that names no entry.",
            "Must be the name of a keyring entry or an environment variable, without spaces.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def is_test(self) -> bool:
        """Tell whether the account is a test account.

        Returns:
            bool: ``True`` only when ``kind`` is ``AccountKind.TEST``.
        """
        return self.kind is AccountKind.TEST
