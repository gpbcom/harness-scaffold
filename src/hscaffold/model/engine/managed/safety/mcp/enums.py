from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class McpAnswer(StrEnum):
    """An answer the person can give to an MCP finding.

    Attributes:
        ACCEPT: Write the server despite the finding.
        SKIP: Leave the server out.
    """

    ACCEPT = "accept"
    SKIP = "skip"


@unique
class McpFindingKind(StrEnum):
    """What the check of an MCP server entry warns about.

    Attributes:
        CREDENTIAL: A literal value that looks like a credential.
        EXTERNAL_CONTENT: The server fetches external content.
        NOT_HTTPS: A remote address that is not ``https``.
        REMOTE_HOST: A remote address.
        SCAN_PATTERN: A safety scan pattern matched.
        UNPINNED_PACKAGE: A package without an exact version or image digest.
    """

    CREDENTIAL = "credential"
    EXTERNAL_CONTENT = "external-content"
    NOT_HTTPS = "not-https"
    REMOTE_HOST = "remote-host"
    SCAN_PATTERN = "scan-pattern"
    UNPINNED_PACKAGE = "unpinned-package"


@unique
class McpServerOwner(StrEnum):
    """Who an MCP server entry comes from.

    Attributes:
        HARNESS: The harness writes it.
        PACK: A pack brings it.
        TEAM: The team wrote it.
    """

    HARNESS = "harness"
    PACK = "pack"
    TEAM = "team"
