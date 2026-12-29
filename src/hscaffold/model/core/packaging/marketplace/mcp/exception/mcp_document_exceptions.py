from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidMcpDocumentException(SEInvalidModelException):
    """Base class of every exception raised while validating an MCP document."""


class SEMcpDocumentInvalidServers(SEInvalidMcpDocumentException):
    """Raised when ``mcp_servers`` is invalid."""
