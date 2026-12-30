from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from hscaffold.model.module.ticket.done.step.exception import (
    SEDoneStepInvalidCommand,
    SEDoneStepInvalidFolder,
    SEDoneStepInvalidPack,
)


class DoneStep(BaseModel):
    """One command the done check runs for one language pack (UC-F5-05).

    Attributes:
        END_TO_END_NAME (ClassVar[str]): The name of the pack command that runs the end-to-end tests.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults and reads keys in
            kebab-case or snake_case.
        pack (str): The id of the language pack.
        command (ToolchainCommand): The command to run.
        folder (str): The folder the pack owns in the tree, a relative POSIX path.
    """

    END_TO_END_NAME: ClassVar[str] = "e2e"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    pack: str = Field(description="The id of the language pack.")
    command: ToolchainCommand = Field(description="The command to run.")
    folder: str = Field(default=".", description="The folder the pack owns in the tree, a relative POSIX path.")

    @field_validator("pack", mode="before")
    def validate_pack(cls, value: JsonValue) -> str:
        """Check that the pack is a non-empty string.

        Args:
            value (JsonValue): The raw pack id.

        Returns:
            str: The stripped pack id.

        Raises:
            SEDoneStepInvalidPack: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDoneStepInvalidPack(
                f"Invalid pack: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> ToolchainCommand:
        """Check that the command is a toolchain command, or a mapping that becomes one.

        Args:
            value (JsonValue): The raw command, a ``ToolchainCommand`` or a dictionary that is one.

        Returns:
            ToolchainCommand: The validated command.

        Raises:
            SEDoneStepInvalidCommand: If the value is neither, or the mapping is refused.
        """
        if isinstance(value, ToolchainCommand):
            return value
        if not isinstance(value, dict):
            raise SEDoneStepInvalidCommand(
                f"Invalid command: {value!r}.",
                "Must be a toolchain command or a dictionary of its keys.",
            )
        try:
            return ToolchainCommand.model_validate(value)
        except ValidationError as error:
            detail = "; ".join(f"{'.'.join(str(part) for part in e['loc'])}: {e['msg']}" for e in error.errors())
            raise SEDoneStepInvalidCommand(
                f"Invalid command: refused on {detail}.",
                "Fix the command's fields.",
            ) from error
        except SEInvalidModelException as error:
            raise SEDoneStepInvalidCommand(
                f"Invalid command: refused. {error.cause}",
                "Fix the command's field.",
            ) from error

    @field_validator("folder", mode="before")
    def validate_folder(cls, value: JsonValue) -> str:
        """Check that the folder is a relative POSIX path, and turn ``None`` into ``.``.

        Args:
            value (JsonValue): The raw folder.

        Returns:
            str: The stripped folder.

        Raises:
            SEDoneStepInvalidFolder: If the value is not a relative POSIX path.
        """
        if value is None:
            return "."
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=True):
            raise SEDoneStepInvalidFolder(
                f"Invalid folder: {value!r}.",
                "Must be a relative POSIX path with no '..' part.",
            )
        return value.strip()

    @property
    def name(self) -> str:
        """Name the step after its pack, its command and its working folder.

        Returns:
            str: ``<pack>-<command name>``, then ``-`` and the working folder with each ``/`` written ``-`` when that
                folder is not ``.``.
        """
        base = f"{self.pack}-{self.command.name}"
        working_folder = self.command.working_folder
        if working_folder == ".":
            return base
        return f"{base}-{working_folder.replace('/', '-')}"

    @property
    def heavy(self) -> bool:
        """Tell whether the command is heavy.

        Returns:
            bool: True when the cost class of the command is ``CostClass.HEAVY``.
        """
        return self.command.cost_class == CostClass.HEAVY

    @property
    def end_to_end(self) -> bool:
        """Tell whether the command runs the end-to-end tests.

        Returns:
            bool: True when the command is named ``END_TO_END_NAME``.
        """
        return self.command.name == type(self).END_TO_END_NAME

    def location(self, tree: Path) -> Path:
        """Give the folder the command runs in.

        Args:
            tree (Path): The root of the tree the check runs on.

        Returns:
            Path: The tree, the folder and the command's working folder, joined.
        """
        return tree / self.folder / self.command.working_folder
