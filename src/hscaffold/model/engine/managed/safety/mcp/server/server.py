from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Tuple, Type, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    field_serializer,
    field_validator,
    model_validator,
)

# First-party imports
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.managed.safety.mcp.enums import McpServerOwner
from hscaffold.model.engine.managed.safety.mcp.server.exception import (
    SEMcpServerInvalidArgs,
    SEMcpServerInvalidCommand,
    SEMcpServerInvalidEnabledTools,
    SEMcpServerInvalidEnv,
    SEMcpServerInvalidFetchesExternal,
    SEMcpServerInvalidHeaders,
    SEMcpServerInvalidName,
    SEMcpServerInvalidOwner,
    SEMcpServerInvalidPath,
    SEMcpServerInvalidUrl,
    SEMcpServerNoTarget,
)


class McpServer(BaseModel):
    """One MCP server entry, as a file declares it.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and keeps the input out of its errors.
        name (str): The name of the server.
        path (str): The relative path of the file holding the entry, with ``/``.
        owner (McpServerOwner): Who the entry comes from.
        command (Optional[str]): The command of a local server.
        args (List[str]): The arguments of the command.
        env (List[TextEntry]): The environment of the command, written as a mapping.
        url (Optional[str]): The address of a remote server.
        headers (List[TextEntry]): The headers sent to the address, written as a mapping.
        enabled_tools (List[str]): The tools the server enables.
        fetches_external (bool): Whether the server fetches external content.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    name: str = Field(description="The name of the server.")
    path: str = Field(description="The relative path of the file holding the entry, with /.")
    owner: McpServerOwner = Field(default=McpServerOwner.HARNESS, description="Who the entry comes from.")
    command: Optional[str] = Field(default=None, description="The command of a local server.")
    args: List[str] = Field(default_factory=list, description="The arguments of the command.")
    env: List[TextEntry] = Field(default_factory=list, description="The environment of the command.")
    url: Optional[str] = Field(default=None, description="The address of a remote server.")
    headers: List[TextEntry] = Field(default_factory=list, description="The headers sent to the address.")
    enabled_tools: List[str] = Field(default_factory=list, description="The tools the server enables.")
    fetches_external: bool = Field(default=False, description="Whether the server fetches external content.")

    ############################
    # Internal Helpers Methods #
    ############################

    def _entries(self: Union[McpServer, Type[McpServer]], value: JsonValue) -> Optional[List[TextEntry]]:
        """Read a mapping, or a list of entries, into stripped entries.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[List[TextEntry]]: The entries in the input's order, empty for ``None``. ``None`` when the input
                is neither, holds anything but non-empty strings, or gives a key twice.
        """
        if value is None:
            return []
        if isinstance(value, dict):
            pairs: List[Tuple[JsonValue, JsonValue]] = list(value.items())
        elif isinstance(value, list):
            items = [item.model_dump() if isinstance(item, TextEntry) else item for item in value]
            if not all(isinstance(item, dict) and set(item) == {"key", "value"} for item in items):
                return None
            pairs = [(item["key"], item["value"]) for item in items if isinstance(item, dict)]
        else:
            return None
        stripped: Dict[str, str] = {}
        for key, text in pairs:
            if not isinstance(key, str) or not isinstance(text, str) or not key.strip() or not text.strip():
                return None
            if key.strip() in stripped:
                return None
            stripped[key.strip()] = text.strip()
        return [TextEntry(key=key, value=text) for key, text in stripped.items()]

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def shown(self) -> str:
        """Give what the server runs, as the preview shows it.

        Returns:
            str: The command with its arguments, or the address.
        """
        if self.command is not None:
            return " ".join([self.command, *self.args])
        return str(self.url)

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEMcpServerInvalidName: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMcpServerInvalidName(
                f"Invalid name: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a safe relative path, strip it and write it with ``/``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The path, with ``/``.

        Raises:
            SEMcpServerInvalidPath: If the value is no string, is empty, is absolute, holds a colon, or holds an
                empty, ``.`` or ``..`` segment.
        """
        path = value.strip().replace("\\", "/") if isinstance(value, str) else ""
        if ":" in path or any(segment in ("", ".", "..") for segment in path.split("/")):
            raise SEMcpServerInvalidPath(
                f"Invalid path: {value!r}.",  # noqa: E501
                "Must be a relative path with / and no empty, . or .. segment.",
            )
        return path

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> McpServerOwner:
        """Check that ``owner`` is one of ``McpServerOwner`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            McpServerOwner: The owner, ``HARNESS`` for ``None``.

        Raises:
            SEMcpServerInvalidOwner: If the value is no ``McpServerOwner``.
        """
        if value is None:
            return McpServerOwner.HARNESS
        allowed = [member.value for member in McpServerOwner]
        if not isinstance(value, str) or value not in allowed:
            raise SEMcpServerInvalidOwner(
                f"Invalid owner: {value!r}.",  # noqa: E501
                f"Must be one of {', '.join(allowed)}.",
            )
        return McpServerOwner(value)

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> Optional[str]:
        """Check that ``command`` is a non-empty string or ``None`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped command or ``None``.

        Raises:
            SEMcpServerInvalidCommand: If the value is no string or is empty.

        Notes:
            The message names the type only, since the value may hold a credential.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEMcpServerInvalidCommand(
                f"Invalid command: a {type(value).__name__}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("args", mode="before")
    def validate_args(cls, value: JsonValue) -> List[str]:
        """Check that ``args`` is a list of non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped strings, empty for ``None``.

        Raises:
            SEMcpServerInvalidArgs: If the value is no list or holds anything but non-empty strings.

        Notes:
            The message names the type only, since the value may hold a credential.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEMcpServerInvalidArgs(
                f"Invalid args: a {type(value).__name__}.",  # noqa: E501
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("env", mode="before")
    def validate_env(cls, value: JsonValue) -> List[TextEntry]:
        """Check that ``env`` maps non-empty strings to non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input, a mapping or a list of entries.

        Returns:
            List[TextEntry]: The stripped entries, in the input's order, empty for ``None``.

        Raises:
            SEMcpServerInvalidEnv: If the value is no mapping or list of entries, holds anything but non-empty
                strings, or gives a key twice.

        Notes:
            The message names the type only, since the value may hold a credential.
        """
        entries = McpServer._entries(cls, value)
        if entries is None:
            raise SEMcpServerInvalidEnv(
                f"Invalid env: a {type(value).__name__}.",  # noqa: E501
                "Must be a mapping of non-empty strings to non-empty strings.",
            )
        return entries

    @field_serializer("env")
    def serialize_env(self, entries: List[TextEntry]) -> Dict[str, str]:
        """Write ``env`` back as the mapping it is read from.

        Args:
            entries (List[TextEntry]): The entries.

        Returns:
            Dict[str, str]: The values by key, in the list's order.
        """
        return {entry.key: entry.value for entry in entries}

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> Optional[str]:
        """Check that ``url`` is a non-empty string or ``None`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped address or ``None``.

        Raises:
            SEMcpServerInvalidUrl: If the value is no string or is empty.

        Notes:
            The message names the type only, since the value may hold a credential.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEMcpServerInvalidUrl(
                f"Invalid url: a {type(value).__name__}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("headers", mode="before")
    def validate_headers(cls, value: JsonValue) -> List[TextEntry]:
        """Check that ``headers`` maps non-empty strings to non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input, a mapping or a list of entries.

        Returns:
            List[TextEntry]: The stripped entries, in the input's order, empty for ``None``.

        Raises:
            SEMcpServerInvalidHeaders: If the value is no mapping or list of entries, holds anything but non-empty
                strings, or gives a key twice.

        Notes:
            The message names the type only, since the value may hold a credential.
        """
        entries = McpServer._entries(cls, value)
        if entries is None:
            raise SEMcpServerInvalidHeaders(
                f"Invalid headers: a {type(value).__name__}.",  # noqa: E501
                "Must be a mapping of non-empty strings to non-empty strings.",
            )
        return entries

    @field_serializer("headers")
    def serialize_headers(self, entries: List[TextEntry]) -> Dict[str, str]:
        """Write ``headers`` back as the mapping it is read from.

        Args:
            entries (List[TextEntry]): The entries.

        Returns:
            Dict[str, str]: The values by key, in the list's order.
        """
        return {entry.key: entry.value for entry in entries}

    @field_validator("enabled_tools", mode="before")
    def validate_enabled_tools(cls, value: JsonValue) -> List[str]:
        """Check that ``enabled_tools`` is a list of non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped strings, empty for ``None``.

        Raises:
            SEMcpServerInvalidEnabledTools: If the value is no list or holds anything but non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEMcpServerInvalidEnabledTools(
                f"Invalid enabled_tools: {value!r}.",  # noqa: E501
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("fetches_external", mode="before")
    def validate_fetches_external(cls, value: JsonValue) -> bool:
        """Check that ``fetches_external`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag, ``False`` for ``None``.

        Raises:
            SEMcpServerInvalidFetchesExternal: If the value is no boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEMcpServerInvalidFetchesExternal(
                f"Invalid fetches_external: {value!r}.",  # noqa: E501
                "Must be true or false.",
            )
        return value

    @model_validator(mode="after")
    def validate_target(self) -> McpServer:  # noqa: N804
        """Check that exactly one of ``command`` and ``url`` is set.

        Returns:
            McpServer: The server.

        Raises:
            SEMcpServerNoTarget: If both or neither are set.
        """
        if (self.command is None) == (self.url is None):
            raise SEMcpServerNoTarget(
                f"Invalid target of the server {self.name!r}.",  # noqa: E501
                "Must set exactly one of command and url.",
            )
        return self
