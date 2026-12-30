from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.settings.enums import SettingsFormat
from hscaffold.model.engine.managed.settings.spec.exception import (
    SESettingsSpecInvalidFormat,
    SESettingsSpecInvalidPath,
    SESettingsSpecInvalidServers,
    SESettingsSpecInvalidToolList,
)


class SettingsSpec(BaseModel):
    """The declaration of one key-managed file.

    Attributes:
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        path (str): The path of the file, relative, with ``/`` separators.
        format (SettingsFormat): The format of the file.
        servers (Optional[str]): The key holding the MCP servers, if any.
        tool_list (Optional[str]): The key of the per-server tool list, ``tool-list`` in a file, if any.
    """

    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    path: str = Field(description="The path of the file, relative, with / separators.")
    format: SettingsFormat = Field(description="The format of the file.")
    servers: Optional[str] = Field(default=None, description="The key holding the MCP servers, if any.")
    tool_list: Optional[str] = Field(
        default=None, alias="tool-list", description="The key of the per-server tool list, if any."
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _relative(self, value: JsonValue) -> Optional[str]:
        """Read a relative path, a backslash read as a slash.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The path with ``/`` separators, or ``None`` when it is no string, is empty, is absolute,
                starts with a drive letter, or has an empty, ``.`` or ``..`` segment.
        """
        if not isinstance(value, str):
            return None
        text = value.strip().replace("\\", self.PATH_SEPARATOR)
        if re.match(self.DRIVE_PATTERN, text):
            return None
        if any(segment in ("", ".", "..") for segment in text.split(self.PATH_SEPARATOR)):
            return None
        return text

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is relative and read it with ``/`` separators.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SESettingsSpecInvalidPath: If the value is not a relative path.
        """
        text = cls._relative(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESettingsSpecInvalidPath(
                f"Invalid path: {value!r}.", "Must be a relative path that stays inside root."
            )
        return text

    @field_validator("format", mode="before")
    def validate_format(cls, value: JsonValue) -> SettingsFormat:
        """Check that ``format`` is a settings format or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            SettingsFormat: The format.

        Raises:
            SESettingsSpecInvalidFormat: If the value is no format.
        """
        if isinstance(value, SettingsFormat):
            return value
        allowed = [member.value for member in SettingsFormat]
        text = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return SettingsFormat(text)
        raise SESettingsSpecInvalidFormat(f"Invalid format: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("servers", mode="before")
    def validate_servers(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``servers`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped key.

        Raises:
            SESettingsSpecInvalidServers: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SESettingsSpecInvalidServers(f"Invalid servers: {value!r}.", "Must be None or a non-empty string.")
        return text

    @field_validator("tool_list", mode="before")
    def validate_tool_list(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``tool-list`` is a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped key.

        Raises:
            SESettingsSpecInvalidToolList: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SESettingsSpecInvalidToolList(f"Invalid tool-list: {value!r}.", "Must be None or a non-empty string.")
        return text
