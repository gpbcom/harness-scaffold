from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMcpFindingException(SEInvalidModelException):
    """Exception raised when an invalid McpFinding is provided."""


class SEMcpFindingInvalidKind(SEInvalidMcpFindingException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEMcpFindingInvalidPath(SEInvalidMcpFindingException):
    """Exception raised when an invalid ``path`` is provided."""


class SEMcpFindingInvalidServer(SEInvalidMcpFindingException):
    """Exception raised when an invalid ``server`` is provided."""


class SEMcpFindingInvalidSubject(SEInvalidMcpFindingException):
    """Exception raised when an invalid ``subject`` is provided."""


class SEMcpFindingInvalidWhat(SEInvalidMcpFindingException):
    """Exception raised when an invalid ``what`` is provided."""
