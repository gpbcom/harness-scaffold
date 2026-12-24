from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.activity.approval.exception import (
    SEActivityApprovalLineInvalidAuthor,
    SEActivityApprovalLineInvalidKind,
    SEActivityApprovalLineInvalidPeople,
    SEActivityApprovalLineInvalidRoles,
    SEActivityApprovalLineInvalidTicket,
)
from hscaffold.model.module.ticket.approval.enums import ApprovalKind


class ActivityApprovalLine(BaseModel):
    """One plan or push waiting for an approval, with who may give it (E-F9-04, BR-F9-02).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        TICKET_ID_PATTERN (ClassVar[str]): The shape of a ticket id.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        kind (ApprovalKind): What the approval lets go ahead.
        ticket (str): The roadmap id of the ticket.
        author (Optional[str]): The person id of the live claim.
        roles (List[str]): The roles that approve the kind.
        people (List[str]): The ids of the active people holding one of the roles.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    TICKET_ID_PATTERN: ClassVar[str] = r"^T\d+\.\d+$"
    REQUIRED: ClassVar[Dict[str, str]] = {"kind": "kind", "ticket": "ticket"}

    kind: ApprovalKind = Field(description="What the approval lets go ahead.")
    ticket: str = Field(description="The roadmap id of the ticket: T followed by its number.")
    author: Optional[str] = Field(default=None, description="The person id of the live claim.")
    roles: List[str] = Field(default=[], description="The roles that approve the kind.")
    people: List[str] = Field(default=[], description="The ids of the active people holding one of the roles.")

    @model_validator(mode="before")
    def validate_required(cls, data: JsonValue) -> JsonValue:
        """Give a missing required field the value ``None``, so that its own validator refuses it.

        Args:
            data (JsonValue): The raw input.

        Returns:
            JsonValue: The input, with each missing required field set to ``None``.
        """
        if not isinstance(data, dict):
            return data
        missing = {name: None for name, alias in cls.REQUIRED.items() if name not in data and alias not in data}
        return {**missing, **data}

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ApprovalKind:
        """Check that ``kind`` is an ``ApprovalKind`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ApprovalKind: The member.

        Raises:
            SEActivityApprovalLineInvalidKind: If the value is neither an ``ApprovalKind`` nor one of its values.
        """
        if isinstance(value, ApprovalKind):
            return value
        if isinstance(value, str) and value in {member.value for member in ApprovalKind}:
            return ApprovalKind(value)
        raise SEActivityApprovalLineInvalidKind(
            f"Invalid kind: {value!r}.", f"Must be one of: {', '.join(member.value for member in ApprovalKind)}."
        )

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a ticket id.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEActivityApprovalLineInvalidTicket: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TICKET_ID_PATTERN, text):
            raise SEActivityApprovalLineInvalidTicket(
                f"Invalid ticket: {value!r}.", "Must be a ticket id such as T6.12."
            )
        return text

    @field_validator("author", mode="before")
    def validate_author(cls, value: JsonValue) -> Optional[str]:
        """Check that ``author`` is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped person id, or ``None``.

        Raises:
            SEActivityApprovalLineInvalidAuthor: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEActivityApprovalLineInvalidAuthor(f"Invalid author: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("roles", mode="before")
    def validate_roles(cls, value: JsonValue) -> List[str]:
        """Check that ``roles`` is a list of non-empty strings, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped roles.

        Raises:
            SEActivityApprovalLineInvalidRoles: If the value is no list, or holds an item that is no non-empty string.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEActivityApprovalLineInvalidRoles(
                f"Invalid roles: {value!r}.", "Must be a list of non-empty strings."
            )
        return [item.strip() for item in value if isinstance(item, str)]

    @field_validator("people", mode="before")
    def validate_people(cls, value: JsonValue) -> List[str]:
        """Check that ``people`` is a list of non-empty strings, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped person ids.

        Raises:
            SEActivityApprovalLineInvalidPeople: If the value is no list, or holds an item that is no non-empty string.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEActivityApprovalLineInvalidPeople(
                f"Invalid people: {value!r}.", "Must be a list of non-empty strings."
            )
        return [item.strip() for item in value if isinstance(item, str)]
