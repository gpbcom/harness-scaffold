from __future__ import annotations

# Standard library imports
from typing import List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.mcp.catalog.entry.entry import McpToolEntry
from hscaffold.model.module.mcp.catalog.exception import SEMcpCatalogDuplicateTool, SEMcpCatalogInvalidTools


class McpCatalog(BaseModel):
    """The ``mcp`` section of ``conf/app.yaml``: the tools the MCP server offers.

    Attributes:
        tools (List[McpToolEntry]): The tools, each under its own name.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    tools: List[McpToolEntry] = Field(description="The tools of the catalogue, each under its own name.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("tools", mode="before")
    def validate_tools(cls, value: Union[JsonValue, List[McpToolEntry]]) -> List[McpToolEntry]:
        """Check that ``tools`` is a non-empty list of tool entries and keep its order.

        Args:
            value (Union[JsonValue, List[McpToolEntry]]): The raw input.

        Returns:
            List[McpToolEntry]: The entries.

        Raises:
            SEMcpCatalogInvalidTools: If the value is no non-empty list of entries or dicts.
        """
        if not isinstance(value, list) or not value:
            raise SEMcpCatalogInvalidTools(
                f"Invalid tools: {value!r}.",  # noqa: E501
                "Must be a non-empty list of tools.",
            )
        tools: List[McpToolEntry] = []
        for item in value:
            if isinstance(item, McpToolEntry):
                tools.append(item)
            elif isinstance(item, dict):
                tools.append(McpToolEntry.model_validate(item))
            else:
                raise SEMcpCatalogInvalidTools(
                    f"Invalid tools: {value!r}.",  # noqa: E501
                    "Must be a non-empty list of tools.",
                )
        return tools

    @model_validator(mode="after")
    def validate_names(self) -> McpCatalog:  # noqa: N804
        """Check that no two tools share a name.

        Returns:
            McpCatalog: The catalogue itself.

        Raises:
            SEMcpCatalogDuplicateTool: If two tools have one name.
        """
        names: List[str] = []
        for tool in self.tools:
            if tool.name in names:
                raise SEMcpCatalogDuplicateTool(
                    f"Duplicate tool: {tool.name!r}.",  # noqa: E501
                    "Must give each tool its own name.",
                )
            names.append(tool.name)
        return self

    def entry(self, name: str) -> Optional[McpToolEntry]:
        """Find the tool of one name.

        Args:
            name (str): The name of the tool.

        Returns:
            Optional[McpToolEntry]: The entry, or ``None`` when no tool has that name.
        """
        return next((tool for tool in self.tools if tool.name == name), None)
