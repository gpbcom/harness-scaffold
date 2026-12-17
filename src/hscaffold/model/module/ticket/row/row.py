from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.row.exception import (
    SERoadmapTicketRowInvalidDelivers,
    SERoadmapTicketRowInvalidDoneWhen,
    SERoadmapTicketRowInvalidEpic,
    SERoadmapTicketRowInvalidId,
    SERoadmapTicketRowInvalidPhasePage,
    SERoadmapTicketRowInvalidPhaseTitle,
    SERoadmapTicketRowInvalidPrerequisites,
    SERoadmapTicketRowInvalidSprint,
    SERoadmapTicketRowInvalidTitle,
    SERoadmapTicketRowInvalidWhere,
)


class RoadmapTicketRow(BaseModel):
    """One ticket row of the roadmap, as read from its phase page (E-F5-01).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        ID_PATTERN (ClassVar[str]): The shape of a ticket id and of each prerequisite.
        id (str): The ticket's id, as ``T5.06``.
        title (str): The ticket's title.
        phase_title (str): The title of the phase page, without its icon and anchor.
        phase_page (str): The phase page, relative to the project root, written with ``/``.
        sprint (str): The sprint, as ``S15``.
        epic (Optional[str]): The epic, as ``E5.2 Tickets``, if any.
        delivers (str): What the ticket delivers, in plain text.
        where (str): Where the work lives.
        done_when (str): How the ticket is accepted, in plain text.
        prerequisites (List[str]): The ids of the tickets that must be done first.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"

    id: str = Field(description="The ticket's id, as T5.06.")
    title: str = Field(description="The ticket's title.")
    phase_title: str = Field(description="The title of the phase page, without its icon and anchor.")
    phase_page: str = Field(description="The phase page, relative to the project root, written with /.")
    sprint: str = Field(description="The sprint, as S15.")
    epic: Optional[str] = Field(default=None, description="The epic, as E5.2 Tickets, if any.")
    delivers: str = Field(description="What the ticket delivers, in plain text.")
    where: str = Field(description="Where the work lives.")
    done_when: str = Field(description="How the ticket is accepted, in plain text.")
    prerequisites: List[str] = Field(default=[], description="The ids of the tickets that must be done first.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a string matching ``ID_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SERoadmapTicketRowInvalidId: If the value is no string or does not match.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.ID_PATTERN, text):
            raise SERoadmapTicketRowInvalidId(
                f"Invalid id: {value!r}.",
                "Must be T, a number, a dot and two digits.",
            )
        return text

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SERoadmapTicketRowInvalidTitle: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERoadmapTicketRowInvalidTitle(
                f"Invalid title: {value!r}.",
                "Must be a non-empty string.",
            )
        return text

    @field_validator("phase_title", mode="before")
    def validate_phase_title(cls, value: JsonValue) -> str:
        """Check that ``phase_title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SERoadmapTicketRowInvalidPhaseTitle: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERoadmapTicketRowInvalidPhaseTitle(
                f"Invalid phase_title: {value!r}.",
                "Must be a non-empty string.",
            )
        return text

    @field_validator("phase_page", mode="before")
    def validate_phase_page(cls, value: JsonValue) -> str:
        """Check that ``phase_page`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SERoadmapTicketRowInvalidPhasePage: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERoadmapTicketRowInvalidPhasePage(
                f"Invalid phase_page: {value!r}.",
                "Must be a non-empty string.",
            )
        return text

    @field_validator("sprint", mode="before")
    def validate_sprint(cls, value: JsonValue) -> str:
        """Check that ``sprint`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SERoadmapTicketRowInvalidSprint: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERoadmapTicketRowInvalidSprint(
                f"Invalid sprint: {value!r}.",
                "Must be a non-empty string.",
            )
        return text

    @field_validator("epic", mode="before")
    def validate_epic(cls, value: JsonValue) -> Optional[str]:
        """Check that ``epic`` is a non-empty string, strip it, and keep ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SERoadmapTicketRowInvalidEpic: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERoadmapTicketRowInvalidEpic(
                f"Invalid epic: {value!r}.",
                "Must be a non-empty string.",
            )
        return text

    @field_validator("delivers", mode="before")
    def validate_delivers(cls, value: JsonValue) -> str:
        """Check that ``delivers`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SERoadmapTicketRowInvalidDelivers: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERoadmapTicketRowInvalidDelivers(
                f"Invalid delivers: {value!r}.",
                "Must be a non-empty string.",
            )
        return text

    @field_validator("where", mode="before")
    def validate_where(cls, value: JsonValue) -> str:
        """Check that ``where`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SERoadmapTicketRowInvalidWhere: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERoadmapTicketRowInvalidWhere(
                f"Invalid where: {value!r}.",
                "Must be a non-empty string.",
            )
        return text

    @field_validator("done_when", mode="before")
    def validate_done_when(cls, value: JsonValue) -> str:
        """Check that ``done_when`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SERoadmapTicketRowInvalidDoneWhen: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERoadmapTicketRowInvalidDoneWhen(
                f"Invalid done_when: {value!r}.",
                "Must be a non-empty string.",
            )
        return text

    @field_validator("prerequisites", mode="before")
    def validate_prerequisites(cls, value: JsonValue) -> List[str]:
        """Check that ``prerequisites`` is a list of distinct ticket ids, strip them, and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped ids.

        Raises:
            SERoadmapTicketRowInvalidPrerequisites: If the value is no list of distinct ticket ids.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(
            not isinstance(item, str) or not re.fullmatch(cls.ID_PATTERN, item.strip()) for item in value
        ):
            raise SERoadmapTicketRowInvalidPrerequisites(
                f"Invalid prerequisites: {value!r}.",
                "Must be a list of distinct ticket ids, as T5.01.",
            )
        items = [str(item).strip() for item in value]
        if len(set(items)) != len(items):
            raise SERoadmapTicketRowInvalidPrerequisites(
                f"Invalid prerequisites: {value!r}.",
                "Must be a list of distinct ticket ids, as T5.01.",
            )
        return items
