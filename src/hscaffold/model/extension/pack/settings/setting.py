from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.extension.pack.settings.exception import (
    SEPackSettingInvalidCommand,
    SEPackSettingInvalidFile,
    SEPackSettingInvalidKey,
    SEPackSettingInvalidLine,
    SEPackSettingInvalidStatement,
    SEPackSettingInvalidTool,
)


class PackSetting(BaseModel):
    """One rule a project's configuration makes, with the file and line that make it and the command that enforces it.

    Attributes:
        LINE_MIN (ClassVar[int]): The smallest line number, 1.
        statement (str): The rule the setting makes.
        file (str): The relative POSIX path of the file that holds the setting.
        line (int): The line of the file that holds the setting.
        command (Optional[str]): The command that enforces the rule, None when no command enforces it.
        key (Optional[str]): The key path of the setting, such as ``tool.ruff.line-length``.
        tool (Optional[str]): The tool whose setting it is, such as ``ruff``.
    """

    LINE_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    statement: str = Field(description="The rule the setting makes.")
    file: str = Field(description="The relative POSIX path of the file that holds the setting.")
    line: int = Field(description="The line of the file that holds the setting.")
    command: Optional[str] = Field(
        default=None, description="The command that enforces the rule, None when no command enforces it."
    )
    key: Optional[str] = Field(default=None, description="The key path of the setting.")
    tool: Optional[str] = Field(default=None, description="The tool whose setting it is.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("statement", mode="before")
    def validate_statement(cls, value: JsonValue) -> str:
        """Check that ``statement`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped statement.

        Raises:
            SEPackSettingInvalidStatement: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPackSettingInvalidStatement(f"Invalid statement: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> str:
        """Check that ``file`` is a relative POSIX path other than the root and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEPackSettingInvalidFile: If the value is no string or no relative file path.
        """
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=False):
            raise SEPackSettingInvalidFile(f"Invalid file: {value!r}.", "Must be a relative POSIX path of one file.")
        return value.strip()

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer of at least ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SEPackSettingInvalidLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEPackSettingInvalidLine(f"Invalid line: {value!r}.", f"Must be at least {cls.LINE_MIN}.")
        return value

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> Optional[str]:
        """Check that ``command`` is None or a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped command, or None.

        Raises:
            SEPackSettingInvalidCommand: If the value is neither None nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEPackSettingInvalidCommand(f"Invalid command: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> Optional[str]:
        """Check that ``key`` is None or a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped key, or None.

        Raises:
            SEPackSettingInvalidKey: If the value is neither None nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEPackSettingInvalidKey(f"Invalid key: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> Optional[str]:
        """Check that ``tool`` is None or a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped tool, or None.

        Raises:
            SEPackSettingInvalidTool: If the value is neither None nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEPackSettingInvalidTool(f"Invalid tool: {value!r}.", "Must be a non-empty string.")
        return value.strip()
