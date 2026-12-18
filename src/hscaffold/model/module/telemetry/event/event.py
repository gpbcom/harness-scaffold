from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.telemetry.enums import CommandOutcome, SystemFamily
from hscaffold.model.module.telemetry.event.exception import (
    SETelemetryEventInvalidCommand,
    SETelemetryEventInvalidOutcome,
    SETelemetryEventInvalidSystem,
    SETelemetryEventInvalidVersion,
)


class TelemetryEvent(BaseModel):
    """One anonymous usage event, the only thing telemetry ever sends.

    Attributes:
        COMMAND_PATTERN (ClassVar[re.Pattern[str]]): The shape of a command name.
        VERSION_PATTERN (ClassVar[re.Pattern[str]]): The shape of a version.
        command (str): The name of the command that ran.
        outcome (CommandOutcome): How the command ended.
        version (str): The version of the engine.
        system (SystemFamily): The family of operating system.

    Notes:
        - **The event is the privacy boundary**: it holds these four fields and no other, and its patterns refuse
          anything that could be a path, a sentence or a name.
        - No message quotes a refused value.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    COMMAND_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^[a-z][a-z0-9-]{0,31}$")
    VERSION_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^[0-9A-Za-z.+!-]{1,64}$")

    command: str = Field(
        description="The name of the command that ran, such as init, in lower case with no path or argument."
    )
    outcome: CommandOutcome = Field(description="Whether the command succeeded, failed or refused to run.")
    version: str = Field(description="The version number of the engine, such as 0.1.0.")
    system: SystemFamily = Field(description="The family of operating system: linux, macos, windows or other.")

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> str:
        """Check the command name.

        Args:
            value (JsonValue): The raw command name.

        Returns:
            str: The command name.

        Raises:
            SETelemetryEventInvalidCommand: If it is not a short lower-case name.
        """
        if isinstance(value, str) and TelemetryEvent.COMMAND_PATTERN.fullmatch(value):
            return value
        raise SETelemetryEventInvalidCommand(
            "Invalid command name.",
            "Must be a lower-case name of up to 32 letters, digits and hyphens.",
        )

    @field_validator("outcome", mode="before")
    def validate_outcome(cls, value: JsonValue) -> CommandOutcome:
        """Check the outcome.

        Args:
            value (JsonValue): A ``CommandOutcome`` or its exact value.

        Returns:
            CommandOutcome: The outcome.

        Raises:
            SETelemetryEventInvalidOutcome: If the value is not an outcome.
        """
        if isinstance(value, CommandOutcome):
            return value
        if isinstance(value, str) and value in {outcome.value for outcome in CommandOutcome}:
            return CommandOutcome(value)
        raise SETelemetryEventInvalidOutcome(
            "Invalid outcome.",
            f"Use one of: {', '.join(outcome.value for outcome in CommandOutcome)}.",
        )

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check the version.

        Args:
            value (JsonValue): The raw version.

        Returns:
            str: The version.

        Raises:
            SETelemetryEventInvalidVersion: If it is not a version number.
        """
        if isinstance(value, str) and TelemetryEvent.VERSION_PATTERN.fullmatch(value):
            return value
        raise SETelemetryEventInvalidVersion(
            "Invalid version.",
            "Must be 1 to 64 letters, digits, dots, plus signs, exclamation marks or hyphens.",
        )

    @field_validator("system", mode="before")
    def validate_system(cls, value: JsonValue) -> SystemFamily:
        """Check the system family.

        Args:
            value (JsonValue): A ``SystemFamily`` or its exact value.

        Returns:
            SystemFamily: The system family.

        Raises:
            SETelemetryEventInvalidSystem: If the value is not a system family.
        """
        if isinstance(value, SystemFamily):
            return value
        if isinstance(value, str) and value in {system.value for system in SystemFamily}:
            return SystemFamily(value)
        raise SETelemetryEventInvalidSystem(
            "Invalid system.",
            f"Use one of: {', '.join(system.value for system in SystemFamily)}.",
        )
