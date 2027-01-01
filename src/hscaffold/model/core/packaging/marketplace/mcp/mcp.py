from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.packaging.marketplace.mcp.entry.entry import McpServerEntry
from hscaffold.model.core.packaging.marketplace.mcp.exception import SEMcpDocumentInvalidServers
from hscaffold.model.core.packaging.marketplace.server.server import McpServer


class McpDocument(BaseModel):
    """Content of the MCP file of a plugin bundle, ``.mcp.json`` or ``mcp.json``.

    Attributes:
        KEBAB_CASE (ClassVar[re.Pattern[str]]): Pattern of a kebab-case word.
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        mcp_servers (List[McpServerEntry]): The MCP servers, dumped by name, under the key ``mcpServers`` in the file.
    """

    KEBAB_CASE: ClassVar[re.Pattern[str]] = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    mcp_servers: List[McpServerEntry] = Field(alias="mcpServers", description="The MCP servers, by name.")

    @field_validator("mcp_servers", mode="before")
    def validate_mcp_servers(cls, value: Union[JsonValue, List[McpServerEntry]]) -> List[McpServerEntry]:
        """Read the servers from a mapping of name to server or from a list of entries, with kebab-case names.

        Args:
            value (Union[JsonValue, List[McpServerEntry]]): The raw servers.

        Returns:
            List[McpServerEntry]: The servers, in their order.

        Raises:
            SEMcpDocumentInvalidServers: If the value is no non-empty mapping or list of entries, or a name is not in
                kebab-case or is given twice.
            SEInvalidMcpServerException: If a server holds an invalid field.
        """
        refusal = SEMcpDocumentInvalidServers(
            f"Invalid mcp_servers: {value!r}.", "Must be a non-empty mapping with kebab-case names."
        )
        pairs: List[Union[JsonValue, Dict[str, Union[JsonValue, McpServer]]]] = []
        if isinstance(value, dict):
            pairs.extend({"name": name, "server": server} for name, server in value.items())
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, McpServerEntry):
                    pair: Dict[str, Union[JsonValue, McpServer]] = {"name": item.name, "server": item.server}
                    pairs.append(pair)
                else:
                    pairs.append(item)
        named: Dict[str, Union[JsonValue, McpServer]] = {}
        for candidate in pairs:
            if not isinstance(candidate, dict) or set(candidate) != {"name", "server"}:
                raise refusal
            name = candidate["name"]
            if not isinstance(name, str) or not cls.KEBAB_CASE.fullmatch(name) or name in named:
                raise refusal
            named[name] = candidate["server"]
        if not named:
            raise refusal
        return [McpServerEntry(name=name, server=McpServer.model_validate(server)) for name, server in named.items()]

    @field_serializer("mcp_servers")
    def serialize_mcp_servers(self, mcp_servers: List[McpServerEntry]) -> Dict[str, McpServer]:
        """Write the servers back as the mapping of name to server.

        Args:
            mcp_servers (List[McpServerEntry]): The servers of the document.

        Returns:
            Dict[str, McpServer]: Each server by its name, in the list's order.
        """
        return {entry.name: entry.server for entry in mcp_servers}
