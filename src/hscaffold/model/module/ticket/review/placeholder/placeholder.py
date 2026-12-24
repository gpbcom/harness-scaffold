from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.review.placeholder.exception import (
    SEReviewPlaceholdersInvalidAssumptions,
    SEReviewPlaceholdersInvalidDiff,
    SEReviewPlaceholdersInvalidFindings,
    SEReviewPlaceholdersInvalidTicket,
    SEReviewPlaceholdersInvalidTicketFile,
)


class ReviewPlaceholders(BaseModel):
    """The value of each placeholder of the review templates (UC-F5-06).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        ticket (str): The ticket.
        ticket_file (str): The path of its ``TICKET.md``, the ``ticket-file`` placeholder.
        diff (str): The diff of the ticket's own files, kept as given.
        assumptions (str): The assumptions, one per line.
        findings (str): The findings, one per line.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    ticket: str = Field(description="The ticket.")
    ticket_file: str = Field(description="The path of the TICKET.md of the ticket.")
    diff: str = Field(description="The diff of the ticket's own files.")
    assumptions: str = Field(description="The assumptions, one per line.")
    findings: str = Field(description="The findings, one per line.")

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text.

        Raises:
            SEReviewPlaceholdersInvalidTicket: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEReviewPlaceholdersInvalidTicket(
                f"Invalid ticket: {type(value).__name__}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("ticket_file", mode="before")
    def validate_ticket_file(cls, value: JsonValue) -> str:
        """Check that ``ticket_file`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text.

        Raises:
            SEReviewPlaceholdersInvalidTicketFile: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEReviewPlaceholdersInvalidTicketFile(
                f"Invalid ticket_file: {type(value).__name__}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("diff", mode="before")
    def validate_diff(cls, value: JsonValue) -> str:
        """Check that ``diff`` is a string, kept as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text.

        Raises:
            SEReviewPlaceholdersInvalidDiff: If the value is no string.
        """
        if not isinstance(value, str):
            raise SEReviewPlaceholdersInvalidDiff(
                f"Invalid diff: {type(value).__name__}.",  # noqa: E501
                "Must be a string.",
            )
        return value

    @field_validator("assumptions", mode="before")
    def validate_assumptions(cls, value: JsonValue) -> str:
        """Check that ``assumptions`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text.

        Raises:
            SEReviewPlaceholdersInvalidAssumptions: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEReviewPlaceholdersInvalidAssumptions(
                f"Invalid assumptions: {type(value).__name__}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("findings", mode="before")
    def validate_findings(cls, value: JsonValue) -> str:
        """Check that ``findings`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text.

        Raises:
            SEReviewPlaceholdersInvalidFindings: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEReviewPlaceholdersInvalidFindings(
                f"Invalid findings: {type(value).__name__}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()
