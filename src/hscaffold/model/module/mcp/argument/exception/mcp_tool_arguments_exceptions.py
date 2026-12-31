from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMcpToolArgumentsException(SEInvalidModelException):
    """Exception raised when an invalid McpToolArguments is provided."""


class SEMcpToolArgumentsInvalidPhase(SEInvalidMcpToolArgumentsException):
    """Exception raised when an invalid ``phase`` is provided."""


class SEMcpToolArgumentsInvalidRefresh(SEInvalidMcpToolArgumentsException):
    """Exception raised when an invalid ``refresh`` is provided."""


class SEMcpToolArgumentsInvalidScope(SEInvalidMcpToolArgumentsException):
    """Exception raised when an invalid ``scope`` is provided."""


class SEMcpToolArgumentsInvalidTicket(SEInvalidMcpToolArgumentsException):
    """Exception raised when an invalid ``ticket`` is provided."""
