from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.marketplace.server.exception import (
    SEMcpServerInvalidArgs,
    SEMcpServerInvalidCommand,
)


class McpServer(BaseModel):
    """MCP server a plugin bundle declares, started with no environment value.

    Attributes:
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        command (str): Program that starts the server.
        args (List[str]): Arguments of the program.
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    command: str = Field(description="Program that starts the server.")
    args: List[str] = Field(default_factory=list, description="Arguments of the program.")

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> str:
        """Check that the command is one word.

        Args:
            value (JsonValue): The raw command.

        Returns:
            str: The command, stripped.

        Raises:
            SEMcpServerInvalidCommand: If the value is not a non-blank string with no whitespace inside.
        """
        if isinstance(value, str):
            words = value.split()
            if len(words) == 1:
                return words[0]
        raise SEMcpServerInvalidCommand(
            f"Invalid command: {value!r}.", "Must be a non-blank string with no whitespace inside."
        )

    @field_validator("args", mode="before")
    def validate_args(cls, value: JsonValue) -> List[str]:
        """Check that the arguments are a list of non-blank strings.

        Args:
            value (JsonValue): The raw arguments.

        Returns:
            List[str]: The arguments, each stripped, or an empty list for ``None``.

        Raises:
            SEMcpServerInvalidArgs: If the value is not a list of non-blank strings.
        """
        if value is None:
            return []
        if isinstance(value, list):
            words = [item.strip() for item in value if isinstance(item, str) and item.strip()]
            if len(words) == len(value):
                return words
        raise SEMcpServerInvalidArgs(f"Invalid args: {value!r}.", "Must be a list of non-blank strings.")
