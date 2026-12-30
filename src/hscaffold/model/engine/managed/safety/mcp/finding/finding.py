from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.safety.mcp.enums import McpFindingKind
from hscaffold.model.engine.managed.safety.mcp.finding.exception import (
    SEMcpFindingInvalidKind,
    SEMcpFindingInvalidPath,
    SEMcpFindingInvalidServer,
    SEMcpFindingInvalidSubject,
    SEMcpFindingInvalidWhat,
)


class McpFinding(BaseModel):
    """One thing an MCP server entry is warned about.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        server (str): The name of the server.
        path (str): The relative path of the file holding the entry, with ``/``.
        kind (McpFindingKind): What the finding warns about.
        subject (str): The package, host, env or header name, ``args[<n>]``, pattern name or server name.
        what (str): A sentence that describes the finding, never quoting a value.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    server: str = Field(description="The name of the server.")
    path: str = Field(description="The relative path of the file holding the entry, with /.")
    kind: McpFindingKind = Field(description="What the finding warns about.")
    subject: str = Field(description="What in the entry the finding is about.")
    what: str = Field(description="A sentence that describes the finding, never quoting a value.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def refused(self) -> bool:
        """Tell whether the finding refuses the entry, whatever the person answers.

        Returns:
            bool: ``True`` for a credential.
        """
        return self.kind == McpFindingKind.CREDENTIAL

    @field_validator("server", mode="before")
    def validate_server(cls, value: JsonValue) -> str:
        """Check that ``server`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEMcpFindingInvalidServer: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMcpFindingInvalidServer(
                f"Invalid server: {value!r}.",  # noqa: E501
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
            SEMcpFindingInvalidPath: If the value is no string, is empty, is absolute, holds a colon, or holds an
                empty, ``.`` or ``..`` segment.
        """
        path = value.strip().replace("\\", "/") if isinstance(value, str) else ""
        if ":" in path or any(segment in ("", ".", "..") for segment in path.split("/")):
            raise SEMcpFindingInvalidPath(
                f"Invalid path: {value!r}.",  # noqa: E501
                "Must be a relative path with / and no empty, . or .. segment.",
            )
        return path

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> McpFindingKind:
        """Check that ``kind`` is one of ``McpFindingKind`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            McpFindingKind: The kind.

        Raises:
            SEMcpFindingInvalidKind: If the value is no ``McpFindingKind``.
        """
        allowed = [member.value for member in McpFindingKind]
        if not isinstance(value, str) or value not in allowed:
            raise SEMcpFindingInvalidKind(
                f"Invalid kind: {value!r}.",  # noqa: E501
                f"Must be one of {', '.join(allowed)}.",
            )
        return McpFindingKind(value)

    @field_validator("subject", mode="before")
    def validate_subject(cls, value: JsonValue) -> str:
        """Check that ``subject`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped subject.

        Raises:
            SEMcpFindingInvalidSubject: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMcpFindingInvalidSubject(
                f"Invalid subject: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("what", mode="before")
    def validate_what(cls, value: JsonValue) -> str:
        """Check that ``what`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped sentence.

        Raises:
            SEMcpFindingInvalidWhat: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMcpFindingInvalidWhat(
                f"Invalid what: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()
