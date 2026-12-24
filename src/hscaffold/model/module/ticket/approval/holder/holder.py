from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.approval.holder.exception import (
    SERoleHoldersInvalidPeople,
    SERoleHoldersInvalidRole,
)


class RoleHolders(BaseModel):
    """One role that approves a kind of step, with the people who hold it.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        role (str): The name of the role.
        people (List[str]): The ids of the active people who hold the role, empty when nobody does.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str = Field(description="The name of the role.")
    people: List[str] = Field(description="The ids of the active people who hold the role, empty when nobody does.")

    @field_validator("role", mode="before")
    def validate_role(cls, value: JsonValue) -> str:
        """Check that ``role`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped role name.

        Raises:
            SERoleHoldersInvalidRole: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERoleHoldersInvalidRole(f"Invalid role: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("people", mode="before")
    def validate_people(cls, value: JsonValue) -> List[str]:
        """Check that ``people`` is a list of non-empty ids and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped ids, in their order.

        Raises:
            SERoleHoldersInvalidPeople: If the value is no such list.
        """
        if isinstance(value, list) and all(isinstance(item, str) and item.strip() for item in value):
            return [str(item).strip() for item in value]
        raise SERoleHoldersInvalidPeople(f"Invalid people: {value!r}.", "Must be a list of non-empty ids.")
