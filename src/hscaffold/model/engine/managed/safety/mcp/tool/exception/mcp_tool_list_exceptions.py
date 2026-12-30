from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMcpToolListException(SEInvalidModelException):
    """Exception raised when an invalid McpToolList is provided."""


class SEMcpToolListInvalidKey(SEInvalidMcpToolListException):
    """Exception raised when an invalid ``key`` is provided."""


class SEMcpToolListInvalidLack(SEInvalidMcpToolListException):
    """Exception raised when an invalid ``lack`` is provided."""


class SEMcpToolListInvalidServer(SEInvalidMcpToolListException):
    """Exception raised when an invalid ``server`` is provided."""


class SEMcpToolListInvalidTools(SEInvalidMcpToolListException):
    """Exception raised when an invalid ``tools`` is provided."""
