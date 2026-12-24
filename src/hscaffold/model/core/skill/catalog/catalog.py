from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.skill.catalog.exception import (
    SEHarnessCommandCatalogDuplicateName,
    SEHarnessCommandCatalogInvalidCommands,
)
from hscaffold.model.core.skill.command.command import HarnessCommand
from hscaffold.model.core.skill.command.enums import CommandKind


class HarnessCommandCatalog(BaseModel):
    """The catalogue of the commands of the harness (D40).

    Attributes:
        commands (List[HarnessCommand]): The commands, in catalogue order.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    commands: List[HarnessCommand] = Field(default_factory=list, description="The commands of the harness.")

    @field_validator("commands", mode="before")
    def validate_commands(cls, value: JsonValue) -> List[JsonValue]:
        """Check the commands.

        Args:
            value (JsonValue): The raw list, or None.

        Returns:
            List[JsonValue]: The list, validated item by item afterwards, or an empty one.

        Raises:
            SEHarnessCommandCatalogInvalidCommands: If it is not a list.
        """
        if value is None:
            return []
        if isinstance(value, list):
            return value
        raise SEHarnessCommandCatalogInvalidCommands(
            f"Invalid commands: {value!r}.",
            "Must be a list of commands.",
        )

    @model_validator(mode="after")
    def validate_unique_names(self) -> HarnessCommandCatalog:  # noqa: N804
        """Check that no two commands share a name.

        Returns:
            HarnessCommandCatalog: The model.

        Raises:
            SEHarnessCommandCatalogDuplicateName: If two commands have the same name.
        """
        names = [command.name for command in self.commands]
        duplicates = sorted({name for name in names if names.count(name) > 1})
        if duplicates:
            raise SEHarnessCommandCatalogDuplicateName(
                f"Invalid commands: {duplicates!r}.",
                "Must be commands that each have a name of their own.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def person_commands(self) -> List[HarnessCommand]:
        """List the commands a person runs.

        Returns:
            List[HarnessCommand]: The person commands, in catalogue order.
        """
        return [command for command in self.commands if command.kind is CommandKind.PERSON]

    def terminal_commands(self) -> List[HarnessCommand]:
        """List the commands that run in a terminal only.

        Returns:
            List[HarnessCommand]: The terminal commands, in catalogue order.
        """
        return [command for command in self.commands if command.kind is CommandKind.TERMINAL]

    def find(self, name: str) -> Optional[HarnessCommand]:
        """Find the command of a name.

        Args:
            name (str): The name of the command.

        Returns:
            Optional[HarnessCommand]: The command, or None when the catalogue has none of that name.
        """
        return next((command for command in self.commands if command.name == name), None)
