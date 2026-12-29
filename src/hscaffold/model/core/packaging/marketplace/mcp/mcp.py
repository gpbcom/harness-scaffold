from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.marketplace.mcp.exception import SEMcpDocumentInvalidServers
from hscaffold.model.core.packaging.marketplace.server.server import McpServer


class McpDocument(BaseModel):
    """Content of the MCP file of a plugin bundle, ``.mcp.json`` or ``mcp.json``.

    Attributes:
        KEBAB_CASE (ClassVar[re.Pattern[str]]): Pattern of a kebab-case word.
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        mcp_servers (Dict[str, McpServer]): The MCP servers, by name, under the key ``mcpServers`` in the file.
    """

    KEBAB_CASE: ClassVar[re.Pattern[str]] = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    mcp_servers: Dict[str, McpServer] = Field(alias="mcpServers", description="The MCP servers, by name.")

    @field_validator("mcp_servers", mode="before")
    def validate_mcp_servers(
        cls, value: Union[JsonValue, Dict[str, McpServer]]
    ) -> Union[JsonValue, Dict[str, McpServer]]:
        """Check that the servers are a non-empty mapping with kebab-case names.

        Args:
            value (Union[JsonValue, Dict[str, McpServer]]): The raw servers.

        Returns:
            Union[JsonValue, Dict[str, McpServer]]: The mapping, its servers still to be validated.

        Raises:
            SEMcpDocumentInvalidServers: If the value is not a non-empty mapping with kebab-case names.
        """
        if (
            isinstance(value, dict)
            and value
            and all(isinstance(name, str) and cls.KEBAB_CASE.fullmatch(name) for name in value)
        ):
            return value
        raise SEMcpDocumentInvalidServers(
            f"Invalid mcp_servers: {value!r}.", "Must be a non-empty mapping with kebab-case names."
        )
