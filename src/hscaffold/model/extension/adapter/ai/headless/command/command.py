from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.headless.command.exception import (
    SEHeadlessCommandInvalidArguments,
    SEHeadlessCommandInvalidEnvironment,
    SEHeadlessCommandInvalidStdinText,
    SEHeadlessCommandInvalidWorkingFolder,
)


class HeadlessCommand(BaseModel):
    """The command that runs an AI coding tool without a person.

    Attributes:
        arguments (List[str]): The program and its arguments.
        environment (Dict[str, str]): The environment variables to set.
        working_folder (str): The folder the command runs in.
        stdin_text (str): The text sent on the standard input.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    arguments: List[str] = Field(description="The program and its arguments.")
    environment: Dict[str, str] = Field(default={}, description="The environment variables to set.")
    working_folder: str = Field(description="The folder the command runs in.")
    stdin_text: str = Field(default="", description="The text sent on the standard input.")

    @field_validator("arguments", mode="before")
    def validate_arguments(cls, value: JsonValue) -> List[str]:
        """Check that the arguments are a non-empty list of non-empty strings.

        Args:
            value (JsonValue): The raw arguments.

        Returns:
            List[str]: The arguments, as given.

        Raises:
            SEHeadlessCommandInvalidArguments: If the value is not such a list.
        """
        if (
            not isinstance(value, (list, tuple))
            or not value
            or not all(isinstance(item, str) and item for item in value)
        ):
            raise SEHeadlessCommandInvalidArguments(
                f"Invalid arguments: {value!r}.",
                "Must be a non-empty list of non-empty strings.",
            )
        return [str(item) for item in value]

    @field_validator("environment", mode="before")
    def validate_environment(cls, value: JsonValue) -> Dict[str, str]:
        """Check that the environment maps names without ``=`` to strings.

        Args:
            value (JsonValue): The raw environment.

        Returns:
            Dict[str, str]: The environment, empty if None.

        Raises:
            SEHeadlessCommandInvalidEnvironment: If the value is not such a mapping.
        """
        if value is None:
            return {}
        if not isinstance(value, dict) or not all(
            isinstance(key, str) and key and "=" not in key and isinstance(item, str) for key, item in value.items()
        ):
            raise SEHeadlessCommandInvalidEnvironment(
                f"Invalid environment: a {type(value).__name__}.",
                "Must map non-empty names without '=' to strings.",
            )
        return {str(key): str(item) for key, item in value.items()}

    @field_validator("working_folder", mode="before")
    def validate_working_folder(cls, value: JsonValue) -> str:
        """Check that the working folder is a non-empty string.

        Args:
            value (JsonValue): The raw working folder.

        Returns:
            str: The stripped working folder.

        Raises:
            SEHeadlessCommandInvalidWorkingFolder: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEHeadlessCommandInvalidWorkingFolder(
                f"Invalid working_folder: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("stdin_text", mode="before")
    def validate_stdin_text(cls, value: JsonValue) -> str:
        """Check that the standard input text is a string.

        Args:
            value (JsonValue): The raw text.

        Returns:
            str: The text as given, empty if None.

        Raises:
            SEHeadlessCommandInvalidStdinText: If the value is not a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEHeadlessCommandInvalidStdinText(
                f"Invalid stdin_text: {value!r}.",
                "Must be a string.",
            )
        return value
