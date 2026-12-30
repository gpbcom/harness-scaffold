from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.safety.mcp.tool.exception import (
    SEMcpToolListInvalidKey,
    SEMcpToolListInvalidLack,
    SEMcpToolListInvalidServer,
    SEMcpToolListInvalidTools,
)


class McpToolList(BaseModel):
    """The tool list of one MCP server, as it is written for one tool.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        server (str): The name of the server.
        key (Optional[str]): The key of the per-server tool list, ``enabled_tools`` for Codex.
        tools (List[str]): The tools the server enables.
        lack (Optional[str]): The sentence that reports what the AI coding tool lacks.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    server: str = Field(description="The name of the server.")
    key: Optional[str] = Field(default=None, description="The key of the per-server tool list of the AI coding tool.")
    tools: List[str] = Field(default_factory=list, description="The tools the server enables.")
    lack: Optional[str] = Field(default=None, description="The sentence that reports what the AI coding tool lacks.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("server", mode="before")
    def validate_server(cls, value: JsonValue) -> str:
        """Check that ``server`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEMcpToolListInvalidServer: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMcpToolListInvalidServer(
                f"Invalid server: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> Optional[str]:
        """Check that ``key`` is a non-empty string or ``None`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped key or ``None``.

        Raises:
            SEMcpToolListInvalidKey: If the value is no string or is empty.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEMcpToolListInvalidKey(
                f"Invalid key: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("tools", mode="before")
    def validate_tools(cls, value: JsonValue) -> List[str]:
        """Check that ``tools`` is a list of non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped strings, empty for ``None``.

        Raises:
            SEMcpToolListInvalidTools: If the value is no list or holds anything but non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEMcpToolListInvalidTools(
                f"Invalid tools: {value!r}.",  # noqa: E501
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("lack", mode="before")
    def validate_lack(cls, value: JsonValue) -> Optional[str]:
        """Check that ``lack`` is a non-empty string or ``None`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped sentence or ``None``.

        Raises:
            SEMcpToolListInvalidLack: If the value is no string or is empty.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEMcpToolListInvalidLack(
                f"Invalid lack: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()
