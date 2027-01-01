from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.schedule.node.exception import (
    SEGraphTicketInvalidArea,
    SEGraphTicketInvalidDeps,
    SEGraphTicketInvalidExternal,
    SEGraphTicketInvalidField,
    SEGraphTicketInvalidId,
    SEGraphTicketInvalidSize,
    SEGraphTicketInvalidSprint,
)
from hscaffold.model.module.ticket.schedule.wait.wait import FieldWait


class GraphTicket(BaseModel):
    """One ticket of the ticket graph (REQ-T04-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        ID_PATTERN (ClassVar[str]): The shape of a ticket ID, as ``T0.01``.
        id (str): Its ticket ID.
        deps (List[str]): The tickets it needs.
        external (List[str]): The external items it needs.
        area (str): The folders and files it changes.
        size (str): Its size, a key of the graph's hours.
        sprint (Optional[str]): Its sprint.
        field (Optional[FieldWait]): The external item it only exists after.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"

    id: str = Field(description="Its ticket ID, as T0.01.")
    deps: List[str] = Field(default=[], description="The tickets it needs.")
    external: List[str] = Field(default=[], description="The external items it needs.")
    area: str = Field(default="", description="The folders and files it changes.")
    size: str = Field(description="Its size, a key of the graph's hours.")
    sprint: Optional[str] = Field(default=None, description="Its sprint.")
    field: Optional[FieldWait] = Field(default=None, description="The external item it only exists after.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a ticket ID and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ID.

        Raises:
            SEGraphTicketInvalidId: If the value does not match ``ID_PATTERN``.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.ID_PATTERN, text, re.ASCII):
            raise SEGraphTicketInvalidId(
                f"Invalid id: {value!r}.",  # noqa: E501
                "Must be a ticket ID, as T0.01.",
            )
        return text

    @field_validator("deps", mode="before")
    def validate_deps(cls, value: JsonValue) -> List[str]:
        """Check that ``deps`` lists distinct ticket IDs and strip them, or default it.

        Args:
            value (JsonValue): The raw list.

        Returns:
            List[str]: The stripped IDs, empty for ``None``.

        Raises:
            SEGraphTicketInvalidDeps: If the value is no list of distinct ticket IDs.
        """
        if value is None:
            return []
        entries = value if isinstance(value, list) else []
        ids = [entry.strip() for entry in entries if isinstance(entry, str)]
        if (
            not isinstance(value, list)
            or len(set(ids)) != len(value)
            or not all(re.fullmatch(cls.ID_PATTERN, entry, re.ASCII) for entry in ids)
        ):
            raise SEGraphTicketInvalidDeps(
                f"Invalid deps: {value!r}.",  # noqa: E501
                "Must be a list of distinct ticket IDs, as T0.01.",
            )
        return ids

    @field_validator("external", mode="before")
    def validate_external(cls, value: JsonValue) -> List[str]:
        """Check that ``external`` lists non-empty strings and strip them, or default it.

        Args:
            value (JsonValue): The raw list.

        Returns:
            List[str]: The stripped items, empty for ``None``.

        Raises:
            SEGraphTicketInvalidExternal: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        entries = value if isinstance(value, list) else []
        items = [entry.strip() for entry in entries if isinstance(entry, str) and entry.strip()]
        if not isinstance(value, list) or len(items) != len(value):
            raise SEGraphTicketInvalidExternal(
                f"Invalid external: {value!r}.",  # noqa: E501
                "Must be a list of non-empty strings.",
            )
        return items

    @field_validator("area", mode="before")
    def validate_area(cls, value: JsonValue) -> str:
        """Check that ``area`` is a string and strip it, or default it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped area, empty for ``None``.

        Raises:
            SEGraphTicketInvalidArea: If the value is no string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEGraphTicketInvalidArea(
                f"Invalid area: {value!r}.",  # noqa: E501
                "Must be a string.",
            )
        return value.strip()

    @field_validator("size", mode="before")
    def validate_size(cls, value: JsonValue) -> str:
        """Check that ``size`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped size.

        Raises:
            SEGraphTicketInvalidSize: If the value is no non-empty string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEGraphTicketInvalidSize(
                f"Invalid size: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return text

    @field_validator("sprint", mode="before")
    def validate_sprint(cls, value: JsonValue) -> Optional[str]:
        """Check that ``sprint`` is absent or a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped sprint, or ``None``.

        Raises:
            SEGraphTicketInvalidSprint: If the value is an empty string or no string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEGraphTicketInvalidSprint(
                f"Invalid sprint: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return text

    @field_validator("field", mode="before")
    def validate_field(cls, value: Union[JsonValue, FieldWait]) -> Union[JsonValue, FieldWait]:
        """Check that ``field`` is absent, a field wait or a mapping.

        Args:
            value (Union[JsonValue, FieldWait]): The raw input.

        Returns:
            Union[JsonValue, FieldWait]: The input, which Pydantic then validates.

        Raises:
            SEGraphTicketInvalidField: If the value is neither.
        """
        if value is not None and not isinstance(value, (dict, FieldWait)):
            raise SEGraphTicketInvalidField(
                f"Invalid field: {value!r}.",  # noqa: E501
                "Must be a mapping with after, start and end.",
            )
        return value
