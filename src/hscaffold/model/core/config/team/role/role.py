from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.team.role.exception import (
    SETeamRoleInvalidDescription,
    SETeamRoleInvalidName,
    SETeamRoleInvalidTakeOver,
)


class TeamRole(HarnessSection):
    """One role of the ``team.roles`` list of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``team.roles``.
        NAME_PATTERN (ClassVar[str]): The pattern of a role name.
        LEAD (ClassVar[str]): The name of the lead role, which may take over by default.
        name (str): The role's name.
        description (Optional[str]): One line that says what the role does, or ``None``.
        take_over (Optional[bool]): Whether the role may take over another person's work, under the key
            ``take-over``, or ``None`` when not written.
    """

    SECTION: ClassVar[str] = "team.roles"
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9-]+$"
    LEAD: ClassVar[str] = "lead"

    name: str = Field(description="The role's name.")
    description: Optional[str] = Field(default=None, description="One line that says what the role does.")
    take_over: Optional[bool] = Field(default=None, description="Whether the role may take over work.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> JsonValue:
        """Check that the name is lower-case letters, digits and hyphens.

        Args:
            value (JsonValue): The raw name.

        Returns:
            JsonValue: The name.

        Raises:
            SETeamRoleInvalidName: If the value does not match ``NAME_PATTERN``.
        """
        if isinstance(value, str) and re.match(cls.NAME_PATTERN, value):
            return value
        raise SETeamRoleInvalidName(
            f"Invalid name: {value!r}.",
            "Give lower-case letters, digits and hyphens, such as reviewer.",
        )

    @field_validator("description", mode="before")
    def validate_description(cls, value: JsonValue) -> JsonValue:
        """Check that the description is one non-empty line, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw description.

        Returns:
            JsonValue: ``None``, or the stripped description.

        Raises:
            SETeamRoleInvalidDescription: If the value is not one non-empty line.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip() and "\n" not in value.strip() and "\r" not in value.strip():
            return value.strip()
        raise SETeamRoleInvalidDescription(
            f"Invalid description: {value!r}.",
            "Give one non-empty line, or leave the key out.",
        )

    @field_validator("take_over", mode="before")
    def validate_take_over(cls, value: JsonValue) -> JsonValue:
        """Check that ``take-over`` is a boolean, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            JsonValue: ``None``, or the boolean.

        Raises:
            SETeamRoleInvalidTakeOver: If the value is not a boolean.
        """
        if value is None or isinstance(value, bool):
            return value
        raise SETeamRoleInvalidTakeOver(f"Invalid take-over: {value!r}.", "Give true or false, or leave the key out.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def may_take_over(self) -> bool:
        """Tell whether the role may take over another person's work.

        Returns:
            bool: ``take_over`` when written, else whether the role is the lead.
        """
        return self.take_over if self.take_over is not None else self.name == self.LEAD
