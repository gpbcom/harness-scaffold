from __future__ import annotations

# Standard library imports
from typing import Dict, Optional, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    SerializerFunctionWrapHandler,
    ValidationInfo,
    field_validator,
    model_serializer,
)

# First-party imports
from hscaffold.model.core.config.language.command.config import LanguageCommandConfig
from hscaffold.model.core.config.language.command.set.exception import SELanguageCommandSetInvalidCommand
from hscaffold.model.core.config.language.enums import LanguageCommand


class LanguageCommandSet(BaseModel):
    """The commands a ``languages`` entry of harness.yaml sets, one field per command name (D66).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        install (Optional[LanguageCommandConfig]): The command that installs the dependencies, or ``None``.
        format (Optional[LanguageCommandConfig]): The command that formats the code, or ``None``.
        lint (Optional[LanguageCommandConfig]): The command that lints the code, or ``None``.
        typecheck (Optional[LanguageCommandConfig]): The command that checks the types, or ``None``.
        test (Optional[LanguageCommandConfig]): The command that runs the tests, or ``None``.

    Notes:
        - A command that is not set is left out of the dump.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    install: Optional[LanguageCommandConfig] = Field(default=None, description="Installs the dependencies.")
    format: Optional[LanguageCommandConfig] = Field(default=None, description="Formats the code.")
    lint: Optional[LanguageCommandConfig] = Field(default=None, description="Lints the code.")
    typecheck: Optional[LanguageCommandConfig] = Field(default=None, description="Checks the types.")
    test: Optional[LanguageCommandConfig] = Field(default=None, description="Runs the tests.")

    @field_validator("install", "format", "lint", "typecheck", "test", mode="before")
    def validate_command(
        cls, value: Union[JsonValue, LanguageCommandConfig], info: ValidationInfo
    ) -> Union[JsonValue, LanguageCommandConfig]:
        """Check that a command is ``None``, a command or a mapping, whose keys its own model then checks.

        Args:
            value (Union[JsonValue, LanguageCommandConfig]): The raw command, or its model.
            info (ValidationInfo): Names the field being checked.

        Returns:
            Union[JsonValue, LanguageCommandConfig]: The value, unchanged.

        Raises:
            SELanguageCommandSetInvalidCommand: If the value is none of these.

        Notes:
            - The message names only the type, since a person may have typed a credential in a command.
        """
        if value is None or isinstance(value, (dict, LanguageCommandConfig)):
            return value
        raise SELanguageCommandSetInvalidCommand(
            f"Invalid languages.commands.{info.field_name}: a {type(value).__name__} where a mapping is expected.",
            "Give a mapping with the key command.",
        )

    @model_serializer(mode="wrap")
    def serialize_commands(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]:
        """Dump the commands that are set, in the order of the fields.

        Args:
            handler (Callable): The default serialiser.

        Returns:
            Dict[str, JsonValue]: The dump, without the commands that are ``None``.
        """
        return {name: item for name, item in handler(self).items() if item is not None}

    ############################
    # Publicly Exposed Methods #
    ############################

    def command_for(self, command: LanguageCommand) -> Optional[LanguageCommandConfig]:
        """Return the command set under one name.

        Args:
            command (LanguageCommand): The name of the command.

        Returns:
            Optional[LanguageCommandConfig]: The command, or ``None`` when it is not set.

        Notes:
            - Models never log, so the caller logs what it runs.
        """
        match command:
            case LanguageCommand.INSTALL:
                return self.install
            case LanguageCommand.FORMAT:
                return self.format
            case LanguageCommand.LINT:
                return self.lint
            case LanguageCommand.TYPECHECK:
                return self.typecheck
            case LanguageCommand.TEST:
                return self.test
