from __future__ import annotations

# Standard library imports
import shlex
from typing import ClassVar, List, Tuple

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.language.command.exception import (
    SELanguageCommandConfigInvalidCommand,
    SELanguageCommandConfigInvalidWorkingFolder,
)


class LanguageCommandConfig(HarnessSection):
    """One command of a ``languages`` entry of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``languages.commands``.
        SHELL_OPERATORS (ClassVar[Tuple[str, ...]]): The shell operators a command may not hold as an argument.
        command (str): One command line.
        working_folder (str): The relative POSIX folder the command runs in.

    Notes:
        - **A refusal of the command never quotes it**, since a person may have typed a credential in it.
    """

    SECTION: ClassVar[str] = "languages.commands"
    SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = ("&&", "||", "|", ";", "&", ">", ">>", "<")

    command: str = Field(description="One command line.")
    working_folder: str = Field(default=".", description="The relative POSIX folder the command runs in.")

    @model_validator(mode="before")
    def validate_names(cls, value: JsonValue) -> JsonValue:
        """Accept the field name ``working_folder`` as well as the key ``working-folder``.

        Args:
            value (JsonValue): The raw section, or an instance of the model.

        Returns:
            JsonValue: The section with ``working_folder`` renamed to ``working-folder``, else the value unchanged.

        Notes:
            - It runs before the key check of ``HarnessSection``, which knows the kebab-case keys only.
        """
        if isinstance(value, dict) and "working_folder" in value:
            return {("working-folder" if key == "working_folder" else key): item for key, item in value.items()}
        return value

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> JsonValue:
        """Check that the command is one line, with closed quotes and no shell operator.

        Args:
            value (JsonValue): The raw command.

        Returns:
            JsonValue: The stripped command.

        Raises:
            SELanguageCommandConfigInvalidCommand: If the value is not a string, is empty, holds a line break, has
                an unclosed quote or has a shell operator as an argument.
        """
        action = "Give one command line, without a line break, an unclosed quote or a shell operator."
        if not isinstance(value, str) or not value.strip():
            raise SELanguageCommandConfigInvalidCommand(
                "Invalid languages.commands.command: not a command line.", action
            )
        if "\n" in value or "\r" in value:
            raise SELanguageCommandConfigInvalidCommand("Invalid languages.commands.command: a line break.", action)
        stripped = value.strip()
        try:
            tokens = shlex.split(stripped, posix=False)
        except ValueError as error:
            raise SELanguageCommandConfigInvalidCommand(
                "Invalid languages.commands.command: an unclosed quote.", action
            ) from error
        if any(token in cls.SHELL_OPERATORS for token in tokens):
            raise SELanguageCommandConfigInvalidCommand("Invalid languages.commands.command: a shell operator.", action)
        return stripped

    @field_validator("working_folder", mode="before")
    def validate_working_folder(cls, value: JsonValue) -> JsonValue:
        """Check that the working folder is a relative POSIX folder.

        Args:
            value (JsonValue): The raw working folder.

        Returns:
            JsonValue: ``"."`` for ``None``, else the stripped folder.

        Raises:
            SELanguageCommandConfigInvalidWorkingFolder: If the value is not a string, is empty, holds a backslash
                or a ``..`` part, starts with ``/`` or ``~``, or has a drive letter.
        """
        if value is None:
            return "."
        action = "Give a relative folder with forward slashes, inside the project."
        if not isinstance(value, str) or not value.strip():
            raise SELanguageCommandConfigInvalidWorkingFolder(
                f"Invalid languages.commands.working-folder: {value!r}.", action
            )
        folder = value.strip()
        has_drive = len(folder) > 1 and folder[0].isalpha() and folder[1] == ":"
        if "\\" in folder or ".." in folder.split("/") or folder[0] in "/~" or has_drive:
            raise SELanguageCommandConfigInvalidWorkingFolder(
                f"Invalid languages.commands.working-folder: {folder!r}.", action
            )
        return folder

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def arguments(self) -> List[str]:
        """The command line split into its arguments.

        Returns:
            List[str]: The arguments, split in POSIX mode with the quotes removed.
        """
        return shlex.split(self.command, posix=True)
