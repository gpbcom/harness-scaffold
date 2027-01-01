from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional, Sequence, Union

# Third-party imports
from pydantic import Field, JsonValue, SerializerFunctionWrapHandler, field_validator, model_serializer

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.language.command.config import LanguageCommandConfig
from hscaffold.model.core.config.language.command.set.set import LanguageCommandSet
from hscaffold.model.core.config.language.enums import LanguageCommand
from hscaffold.model.core.config.language.exception import (
    SELanguageConfigInvalidCommands,
    SELanguageConfigInvalidId,
    SELanguageConfigInvalidToolchain,
    SELanguageConfigUnknownToolchain,
)
from hscaffold.model.core.config.language.release.config import LanguageReleaseConfig


class LanguageConfig(HarnessSection):
    """One entry of the ``languages`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``languages``.
        id (str): The id of the language pack.
        toolchain (Optional[str]): The toolchain of the pack, or ``None`` for the pack's default.
        commands (Optional[LanguageCommandSet]): The commands the entry sets, or ``None``.
        release (Optional[LanguageReleaseConfig]): The release commands the entry sets, or ``None``.

    Notes:
        - An entry without a toolchain, commands or release is written back as the bare pack id.
    """

    SECTION: ClassVar[str] = "languages"

    id: str = Field(description="The id of the language pack.")
    toolchain: Optional[str] = Field(default=None, description="The toolchain of the pack, or none for its default.")
    commands: Optional[LanguageCommandSet] = Field(default=None, description="The commands the entry sets, by name.")
    release: Optional[LanguageReleaseConfig] = Field(default=None, description="The release commands of the entry.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> JsonValue:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            JsonValue: The stripped id.

        Raises:
            SELanguageConfigInvalidId: If the value is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SELanguageConfigInvalidId(
            f"Invalid languages.id: {value!r}.",
            "Give the id of an installed language pack.",
        )

    @field_validator("toolchain", mode="before")
    def validate_toolchain(cls, value: JsonValue) -> JsonValue:
        """Check that the toolchain is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw toolchain.

        Returns:
            JsonValue: ``None``, or the stripped toolchain.

        Raises:
            SELanguageConfigInvalidToolchain: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SELanguageConfigInvalidToolchain(
            f"Invalid languages.toolchain: {value!r}.",
            "Give the name of a toolchain of the pack, or leave it out for the default.",
        )

    @field_validator("commands", mode="before")
    def validate_commands(cls, value: Union[JsonValue, LanguageCommandSet]) -> Union[JsonValue, LanguageCommandSet]:
        """Check that the commands are a command set or a non-empty mapping of the five command names.

        Args:
            value (Union[JsonValue, LanguageCommandSet]): The raw commands, or their model.

        Returns:
            Union[JsonValue, LanguageCommandSet]: The value, unchanged.

        Raises:
            SELanguageConfigInvalidCommands: If the value sets no command, is no mapping, has a key that is not a
                command name, or gives a command that is neither a mapping nor a command.
        """
        if value is None:
            return None
        names = ", ".join(member.value for member in LanguageCommand)
        action = f"Give a mapping from one or more of {names} to a command."
        if isinstance(value, LanguageCommandSet):
            if all(value.command_for(member) is None for member in LanguageCommand):
                raise SELanguageConfigInvalidCommands("Invalid languages.commands: no command is set.", action)
            return value
        if not isinstance(value, dict) or not value:
            raise SELanguageConfigInvalidCommands("Invalid languages.commands: not a mapping of commands.", action)
        known = {member.value for member in LanguageCommand}
        if any(not isinstance(key, str) or key not in known for key in value):
            raise SELanguageConfigInvalidCommands("Invalid languages.commands: an unknown command name.", action)
        if any(not isinstance(item, (dict, LanguageCommandConfig)) for item in value.values()):
            raise SELanguageConfigInvalidCommands("Invalid languages.commands: a command is not a mapping.", action)
        return value

    @field_validator("release", mode="before")
    def validate_release(cls, value: JsonValue) -> Union[JsonValue, LanguageReleaseConfig]:
        """Keep the raw release for its own model to check.

        Args:
            value (JsonValue): The raw release.

        Returns:
            Union[JsonValue, LanguageReleaseConfig]: ``None``, or the value unchanged.
        """
        return value

    @model_serializer(mode="wrap")
    def serialize_entry(self, handler: SerializerFunctionWrapHandler) -> Union[str, Dict[str, JsonValue]]:
        """Write the entry as its bare id, or as a mapping when it has more than an id.

        Args:
            handler (Callable): The default serialiser, unused.

        Returns:
            Union[str, Dict[str, JsonValue]]: The id, or ``{id, toolchain, commands, release}`` for what is set.
        """
        if self.toolchain is None and self.commands is None and self.release is None:
            return self.id
        written: Dict[str, JsonValue] = {"id": self.id}
        if self.toolchain is not None:
            written["toolchain"] = self.toolchain
        if self.commands is not None:
            written["commands"] = self.commands.model_dump(mode="json")
        if self.release is not None:
            written["release"] = self.release.model_dump(mode="json", exclude_none=True)
        return written

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_toolchain(self, toolchains: Sequence[str]) -> None:
        """Check that the toolchain is one its pack declares.

        Args:
            toolchains (Sequence[str]): The toolchains the pack declares.

        Raises:
            SELanguageConfigUnknownToolchain: If the toolchain is set and not declared.
        """
        if self.toolchain is None or self.toolchain in toolchains:
            return
        raise SELanguageConfigUnknownToolchain(
            f"Invalid languages.toolchain: {self.toolchain!r} for the pack {self.id!r}.",
            f"Use one of the toolchains of {self.id}: {', '.join(toolchains)}.",
        )

    def without_default_toolchain(self, toolchains: Sequence[str]) -> LanguageConfig:
        """Drop the toolchain when it is the first the pack declares, its default.

        Args:
            toolchains (Sequence[str]): The toolchains the pack declares, the default first.

        Returns:
            LanguageConfig: A copy without a toolchain for the default, else this entry.
        """
        if toolchains and self.toolchain == toolchains[0]:
            return self.model_copy(update={"toolchain": None})
        return self
