from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.core.packaging.marketplace.mcp.entry.exception import (
    SEMcpServerEntryInvalidName,
    SEMcpServerEntryInvalidServer,
)
from hscaffold.model.core.packaging.marketplace.server.exception import SEInvalidMcpServerException
from hscaffold.model.core.packaging.marketplace.server.server import McpServer


class McpServerEntry(BaseModel):
    """One named MCP server of an MCP file.

    Attributes:
        KEBAB_CASE (ClassVar[re.Pattern[str]]): Pattern of a kebab-case word.
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        name (str): Name of the server, in kebab-case.
        server (McpServer): The server.
    """

    KEBAB_CASE: ClassVar[re.Pattern[str]] = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="Name of the server.")
    server: McpServer = Field(description="The server.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a kebab-case word.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The name.

        Raises:
            SEMcpServerEntryInvalidName: If the value is not a kebab-case word.
        """
        if isinstance(value, str) and cls.KEBAB_CASE.fullmatch(value):
            return value
        raise SEMcpServerEntryInvalidName(
            f"Invalid name: {value!r}.",  # noqa: E501
            "Must be a kebab-case word.",
        )

    @field_validator("server", mode="before")
    def validate_server(cls, value: Union[JsonValue, McpServer]) -> McpServer:
        """Check that the server is an MCP server or its mapping.

        Args:
            value (Union[JsonValue, McpServer]): The raw server.

        Returns:
            McpServer: The server.

        Raises:
            SEMcpServerEntryInvalidServer: If the value is not a valid server.
        """
        try:
            return McpServer.model_validate(value)
        except (SEInvalidMcpServerException, ValidationError) as error:
            raise SEMcpServerEntryInvalidServer(
                f"Invalid server: a {type(value).__name__}.",  # noqa: E501
                "Must be an MCP server or its mapping.",
            ) from error
