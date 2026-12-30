from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMcpServerException(SEInvalidModelException):
    """Exception raised when an invalid McpServer is provided."""


class SEMcpServerInvalidArgs(SEInvalidMcpServerException):
    """Exception raised when an invalid ``args`` is provided."""


class SEMcpServerInvalidCommand(SEInvalidMcpServerException):
    """Exception raised when an invalid ``command`` is provided."""


class SEMcpServerInvalidEnabledTools(SEInvalidMcpServerException):
    """Exception raised when an invalid ``enabled_tools`` is provided."""


class SEMcpServerInvalidEnv(SEInvalidMcpServerException):
    """Exception raised when an invalid ``env`` is provided."""


class SEMcpServerInvalidFetchesExternal(SEInvalidMcpServerException):
    """Exception raised when an invalid ``fetches_external`` is provided."""


class SEMcpServerInvalidHeaders(SEInvalidMcpServerException):
    """Exception raised when an invalid ``headers`` is provided."""


class SEMcpServerInvalidName(SEInvalidMcpServerException):
    """Exception raised when an invalid ``name`` is provided."""


class SEMcpServerInvalidOwner(SEInvalidMcpServerException):
    """Exception raised when an invalid ``owner`` is provided."""


class SEMcpServerInvalidPath(SEInvalidMcpServerException):
    """Exception raised when an invalid ``path`` is provided."""


class SEMcpServerInvalidUrl(SEInvalidMcpServerException):
    """Exception raised when an invalid ``url`` is provided."""


class SEMcpServerNoTarget(SEInvalidMcpServerException):
    """Exception raised when not exactly one of ``command`` and ``url`` is set."""
