from __future__ import annotations

# Standard library imports
from re import ASCII, fullmatch
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.mcp.argument.exception import (
    SEMcpToolArgumentsInvalidPhase,
    SEMcpToolArgumentsInvalidScope,
    SEMcpToolArgumentsInvalidTicket,
)


class McpToolArguments(BaseModel):
    """The arguments a client gives a tool.

    Attributes:
        TICKET_PATTERN (ClassVar[str]): The shape of a ticket ID.
        PHASE_PATTERN (ClassVar[str]): The shape of a phase ID.
        ticket (Optional[str]): The ticket asked about.
        phase (Optional[str]): The phase asked about.
        scope (Optional[AiToolScope]): Where the AI tool files asked about are installed.

    Notes:
        - **The ticket and the phase must match their pattern, so that no path can be given.**
    """

    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d+$"
    PHASE_PATTERN: ClassVar[str] = r"^P\d+$"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    ticket: Optional[str] = Field(default=None, description="The ID of the ticket asked about.")
    phase: Optional[str] = Field(default=None, description="The ID of the phase asked about.")
    scope: Optional[AiToolScope] = Field(default=None, description="The scope asked about: project or global.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> Optional[str]:
        """Check that ``ticket`` is a ticket ID or ``None`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped ID, or ``None``.

        Raises:
            SEMcpToolArgumentsInvalidTicket: If the value is no ticket ID.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not fullmatch(cls.TICKET_PATTERN, value.strip(), ASCII):
            raise SEMcpToolArgumentsInvalidTicket(
                f"Invalid ticket: {value!r}.",  # noqa: E501
                "Must be a ticket ID such as T1.01.",
            )
        return value.strip()

    @field_validator("phase", mode="before")
    def validate_phase(cls, value: JsonValue) -> Optional[str]:
        """Check that ``phase`` is a phase ID or ``None`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped ID, or ``None``.

        Raises:
            SEMcpToolArgumentsInvalidPhase: If the value is no phase ID.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not fullmatch(cls.PHASE_PATTERN, value.strip(), ASCII):
            raise SEMcpToolArgumentsInvalidPhase(
                f"Invalid phase: {value!r}.",  # noqa: E501
                "Must be a phase ID such as P1.",
            )
        return value.strip()

    @field_validator("scope", mode="before")
    def validate_scope(cls, value: JsonValue) -> Optional[AiToolScope]:
        """Check that ``scope`` is a scope of an AI tool or ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[AiToolScope]: The scope, or ``None``.

        Raises:
            SEMcpToolArgumentsInvalidScope: If the value is no scope.
        """
        if value is None:
            return None
        if not isinstance(value, str) or value.strip() not in [scope.value for scope in AiToolScope]:
            raise SEMcpToolArgumentsInvalidScope(
                f"Invalid scope: {value!r}.",  # noqa: E501
                "Must be project or global.",
            )
        return AiToolScope(value.strip())
