from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.language.enums import LanguageCommand
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.extension.pack.toolchain.proposal.exception import (
    SECommandProposalInvalidCommand,
    SECommandProposalInvalidFile,
    SECommandProposalInvalidLine,
    SECommandProposalInvalidName,
    SECommandProposalInvalidWorkingFolder,
)


class CommandProposal(BaseModel):
    """A command the scan found in a file of the project, proposed to the person.

    Attributes:
        LINE_MIN (ClassVar[int]): The first line number, ``1``.
        name (LanguageCommand): The command's name.
        command (str): The command line, as found.
        working_folder (str): The relative folder the command runs in.
        file (str): The relative path of the file it was found in.
        line (int): The line of that file it was found on.
    """

    LINE_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: LanguageCommand = Field(description="The command's name.")
    command: str = Field(description="The command line, as found.")
    working_folder: str = Field(default=".", description="The relative folder the command runs in.")
    file: str = Field(description="The relative path of the file it was found in.")
    line: int = Field(description="The line of that file it was found on.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> LanguageCommand:
        """Check that the name is a language command.

        Args:
            value (JsonValue): The raw name.

        Returns:
            LanguageCommand: The command.

        Raises:
            SECommandProposalInvalidName: If the value is not a language command.
        """
        if isinstance(value, LanguageCommand):
            return value
        if not isinstance(value, str) or value not in {item.value for item in LanguageCommand}:
            raise SECommandProposalInvalidName(
                f"Invalid name: {value!r}.",
                "Must be one of install, format, lint, typecheck or test.",
            )
        return LanguageCommand(value)

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> str:
        """Check that the command line is a non-empty string.

        Args:
            value (JsonValue): The raw command line.

        Returns:
            str: The stripped command line.

        Raises:
            SECommandProposalInvalidCommand: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SECommandProposalInvalidCommand(
                "Invalid command.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("working_folder", mode="before")
    def validate_working_folder(cls, value: JsonValue) -> str:
        """Check that the working folder is a relative POSIX path.

        Args:
            value (JsonValue): The raw working folder.

        Returns:
            str: The stripped working folder, ``.`` if None.

        Raises:
            SECommandProposalInvalidWorkingFolder: If the value is not a relative path.
        """
        if value is None:
            return "."
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=True):
            raise SECommandProposalInvalidWorkingFolder(
                f"Invalid working_folder: {value!r}.",
                "Must be a relative POSIX path inside the project.",
            )
        return value.strip()

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> str:
        """Check that the file is a relative POSIX path, never the root.

        Args:
            value (JsonValue): The raw file path.

        Returns:
            str: The stripped file path.

        Raises:
            SECommandProposalInvalidFile: If the value is not a relative path.
        """
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=False):
            raise SECommandProposalInvalidFile(
                f"Invalid file: {value!r}.",
                "Must be a relative POSIX path inside the project.",
            )
        return value.strip()

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that the line is an integer of at least ``LINE_MIN``.

        Args:
            value (JsonValue): The raw line.

        Returns:
            int: The line.

        Raises:
            SECommandProposalInvalidLine: If the value is not an integer, or is below ``LINE_MIN``.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SECommandProposalInvalidLine(
                f"Invalid line: {value!r}.",
                f"Must be an integer of at least {cls.LINE_MIN}.",
            )
        return value
