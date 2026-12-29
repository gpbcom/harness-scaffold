from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidMcpServerException(SEInvalidModelException):
    """Base class of every exception raised while validating an MCP server."""


class SEMcpServerInvalidArgs(SEInvalidMcpServerException):
    """Raised when ``args`` is invalid."""


class SEMcpServerInvalidCommand(SEInvalidMcpServerException):
    """Raised when ``command`` is invalid."""
