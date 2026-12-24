from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.draft.exception import (
    SETicketDraftInvalidAssumptions,
    SETicketDraftInvalidCriteria,
    SETicketDraftInvalidDelivers,
    SETicketDraftInvalidOutOfScope,
    SETicketDraftInvalidSections,
)


class TicketDraft(BaseModel):
    """What the ticket-writer answers: the prose parts of a ticket (E-F5-01).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        delivers (str): What the ticket delivers, in Markdown.
        criteria (str): How the ticket is accepted, in Markdown.
        sections (str): A Markdown list of the linked specification sections, each with a quote.
        out_of_scope (str): What the ticket leaves out, in Markdown.
        assumptions (List[str]): The assumptions the writer made.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    delivers: str = Field(description="What the ticket delivers, in Markdown.")
    criteria: str = Field(description="How the ticket is accepted, in Markdown.")
    sections: str = Field(default="", description="The linked specification sections, each with a quote.")
    out_of_scope: str = Field(default="", description="What the ticket leaves out, in Markdown.")
    assumptions: List[str] = Field(default=[], description="The assumptions the writer made.")

    @field_validator("delivers", mode="before")
    def validate_delivers(cls, value: JsonValue) -> str:
        """Check that ``delivers`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SETicketDraftInvalidDelivers: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SETicketDraftInvalidDelivers(
                f"Invalid delivers: {value!r}.",
                "Must be a non-empty string.",
            )
        return text

    @field_validator("criteria", mode="before")
    def validate_criteria(cls, value: JsonValue) -> str:
        """Check that ``criteria`` is a non-empty string, or a list of them, and give its stripped text.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text, a list written as one ``- item`` line per criterion.

        Raises:
            SETicketDraftInvalidCriteria: If the value is no non-empty string and no non-empty list of them.
        """
        if isinstance(value, list):
            items = [item.strip() if isinstance(item, str) else "" for item in value]
            text = "\n".join(f"- {item}" for item in items) if all(items) else ""
        else:
            text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SETicketDraftInvalidCriteria(
                f"Invalid criteria: {value!r}.",
                "Must be a non-empty string or a non-empty list of them.",
            )
        return text

    @field_validator("sections", mode="before")
    def validate_sections(cls, value: JsonValue) -> str:
        """Check that ``sections`` is a string, strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text, possibly empty.

        Raises:
            SETicketDraftInvalidSections: If the value is no string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SETicketDraftInvalidSections(
                f"Invalid sections: {value!r}.",
                "Must be a string.",
            )
        return value.strip()

    @field_validator("out_of_scope", mode="before")
    def validate_out_of_scope(cls, value: JsonValue) -> str:
        """Check that ``out_of_scope`` is a string, strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text, possibly empty.

        Raises:
            SETicketDraftInvalidOutOfScope: If the value is no string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SETicketDraftInvalidOutOfScope(
                f"Invalid out_of_scope: {value!r}.",
                "Must be a string.",
            )
        return value.strip()

    @field_validator("assumptions", mode="before")
    def validate_assumptions(cls, value: JsonValue) -> List[str]:
        """Check that ``assumptions`` is a list of non-empty strings, strip them, and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items.

        Raises:
            SETicketDraftInvalidAssumptions: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SETicketDraftInvalidAssumptions(
                f"Invalid assumptions: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]
