from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.registry.source.server.entry.entry import PackServerEntry
from hscaffold.model.extension.registry.source.server.exception import (
    SEPackServersDuplicateName,
    SEPackServersInvalidServers,
)


class PackServers(BaseModel):
    """The file ``servers.yaml`` of an MCP server pack (REQ-T01-12).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the file of the pack that holds the servers.
        servers (List[PackServerEntry]): The servers of the pack, at least one, their names unique.
    """

    FILE_NAME: ClassVar[str] = "servers.yaml"

    model_config = ConfigDict(extra="forbid", frozen=True)

    servers: List[PackServerEntry] = Field(description="The servers of the pack, at least one.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("servers", mode="before")
    def validate_servers(
        cls, value: Union[JsonValue, List[PackServerEntry]]
    ) -> List[Union[JsonValue, PackServerEntry]]:
        """Check that ``servers`` is a list of at least one server.

        Args:
            value (Union[JsonValue, List[PackServerEntry]]): The raw input.

        Returns:
            List[Union[JsonValue, PackServerEntry]]: The items, each validated next as a ``PackServerEntry``.

        Raises:
            SEPackServersInvalidServers: If the value is no list of servers or is empty.
        """
        if isinstance(value, list) and value and all(isinstance(item, (dict, PackServerEntry)) for item in value):
            return list(value)
        raise SEPackServersInvalidServers(
            f"Invalid servers: {type(value).__name__}.", "Must be a list of at least one server."
        )

    @model_validator(mode="after")
    def validate_names(self) -> PackServers:  # noqa: N804
        """Check that no two servers share one name.

        Returns:
            PackServers: The model.

        Raises:
            SEPackServersDuplicateName: If a name is given twice.
        """
        names: List[str] = [item.name for item in self.servers]
        repeated: List[str] = sorted({name for name in names if names.count(name) > 1})
        if repeated:
            raise SEPackServersDuplicateName(
                f"Invalid servers: the name {', '.join(repeated)} is given twice.", "Must be unique names."
            )
        return self

    def find(self, name: str) -> Optional[PackServerEntry]:
        """Find one server by its name.

        Args:
            name (str): The name of the server.

        Returns:
            Optional[PackServerEntry]: The server, or ``None``.
        """
        return next((item for item in self.servers if item.name == name), None)
