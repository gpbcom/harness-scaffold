from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.team.person.exception import (
    SETeamPersonInvalidActive,
    SETeamPersonInvalidEmail,
    SETeamPersonInvalidGitAccount,
    SETeamPersonInvalidId,
    SETeamPersonInvalidName,
    SETeamPersonInvalidPmAccount,
    SETeamPersonInvalidRoles,
)


class TeamPerson(HarnessSection):
    """One person of the ``team.people`` list of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``team.people``.
        ID_PATTERN (ClassVar[str]): The pattern of a person id and of a role name.
        id (str): The person's id.
        name (str): The person's name.
        git_account (str): The person's account on the git host, under the key ``git-account``.
        roles (List[str]): The names of the person's roles, at least one.
        pm_account (Optional[str]): The account on the tracker, under the key ``pm-account``, or ``None``.
        email (Optional[str]): The person's email address, or ``None``.
        active (bool): Whether the person takes part in the team.
    """

    SECTION: ClassVar[str] = "team.people"
    ID_PATTERN: ClassVar[str] = r"^[a-z0-9-]+$"

    id: str = Field(description="The person's id.")
    name: str = Field(description="The person's name.")
    git_account: str = Field(description="The person's account on the git host.")
    roles: List[str] = Field(description="The names of the person's roles.")
    pm_account: Optional[str] = Field(default=None, description="The person's account on the tracker.")
    email: Optional[str] = Field(default=None, description="The person's email address.")
    active: bool = Field(default=True, description="Whether the person takes part in the team.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> JsonValue:
        """Check that the id is lower-case letters, digits and hyphens.

        Args:
            value (JsonValue): The raw id.

        Returns:
            JsonValue: The id.

        Raises:
            SETeamPersonInvalidId: If the value does not match ``ID_PATTERN``.
        """
        if isinstance(value, str) and re.match(cls.ID_PATTERN, value):
            return value
        raise SETeamPersonInvalidId(
            f"Invalid id: {value!r}.",
            "Give lower-case letters, digits and hyphens, such as ada-l.",
        )

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> JsonValue:
        """Check that the name is a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw name.

        Returns:
            JsonValue: The stripped name.

        Raises:
            SETeamPersonInvalidName: If the value is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SETeamPersonInvalidName(f"Invalid name: {value!r}.", "Give the person's name.")

    @field_validator("git_account", mode="before")
    def validate_git_account(cls, value: JsonValue) -> JsonValue:
        """Check that the git account is a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw git account.

        Returns:
            JsonValue: The stripped account.

        Raises:
            SETeamPersonInvalidGitAccount: If the value is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SETeamPersonInvalidGitAccount(
            f"Invalid git-account: {value!r}.",
            "Give the person's account on the git host.",
        )

    @field_validator("pm_account", mode="before")
    def validate_pm_account(cls, value: JsonValue) -> JsonValue:
        """Check that the tracker account is a non-empty string, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw tracker account.

        Returns:
            JsonValue: ``None``, or the stripped account.

        Raises:
            SETeamPersonInvalidPmAccount: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SETeamPersonInvalidPmAccount(
            f"Invalid pm-account: {value!r}.",
            "Give the person's account on the tracker, or leave the key out.",
        )

    @field_validator("roles", mode="before")
    def validate_roles(cls, value: JsonValue) -> JsonValue:
        """Check that the roles are a non-empty list of distinct role names.

        Args:
            value (JsonValue): The raw roles.

        Returns:
            JsonValue: The list of roles.

        Raises:
            SETeamPersonInvalidRoles: If the value is not such a list.
        """
        if (
            isinstance(value, list)
            and value
            and all(isinstance(item, str) and re.match(cls.ID_PATTERN, item) for item in value)
            and len(set(value)) == len(value)
        ):
            return value
        raise SETeamPersonInvalidRoles(
            f"Invalid roles: {value!r}.",
            "Give at least one role name, in lower-case letters, digits and hyphens, each once.",
        )

    @field_validator("email", mode="before")
    def validate_email(cls, value: JsonValue) -> JsonValue:
        """Check that the email holds an ``@``, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw email.

        Returns:
            JsonValue: ``None``, or the stripped email.

        Raises:
            SETeamPersonInvalidEmail: If the value is not a non-empty string holding ``@``.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip() and "@" in value:
            return value.strip()
        raise SETeamPersonInvalidEmail(
            f"Invalid email: {value!r}.",
            "Give an address such as ada@example.com, or leave the key out.",
        )

    @field_validator("active", mode="before")
    def validate_active(cls, value: JsonValue) -> JsonValue:
        """Check that ``active`` is a boolean, and give ``None`` the default.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            JsonValue: The boolean, or ``True`` for ``None``.

        Raises:
            SETeamPersonInvalidActive: If the value is not a boolean.
        """
        if value is None:
            return True
        if isinstance(value, bool):
            return value
        raise SETeamPersonInvalidActive(f"Invalid active: {value!r}.", "Give true or false.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def tracker_account(self) -> str:
        """Return the account the person has on the tracker.

        Returns:
            str: ``pm_account``, else ``git_account``.
        """
        return self.pm_account if self.pm_account is not None else self.git_account
