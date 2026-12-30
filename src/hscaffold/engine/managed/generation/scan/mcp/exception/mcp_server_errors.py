from __future__ import annotations

from hscaffold.core.exception import SEError


class SEMcpServerError(SEError):
    """Base class for every error raised while checking MCP servers."""


class SEMcpAnswerFileUnreadable(SEMcpServerError):
    """Raised when the MCP answers file cannot be read or is not a valid answers file."""


class SEMcpAnswerFileUnwritable(SEMcpServerError):
    """Raised when the MCP answers file cannot be written."""


class SEMcpServerCredentialRefused(SEMcpServerError):
    """Raised when an MCP server entry holds a literal credential."""


class SEMcpServerFileUnparsable(SEMcpServerError):
    """Raised when a file of MCP servers cannot be read as servers."""
