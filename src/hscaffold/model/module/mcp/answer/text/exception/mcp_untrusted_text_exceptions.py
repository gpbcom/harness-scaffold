from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMcpUntrustedTextException(SEInvalidModelException):
    """Exception raised when an invalid McpUntrustedText is provided."""


class SEMcpUntrustedTextInvalidPath(SEInvalidMcpUntrustedTextException):
    """Exception raised when an invalid ``path`` is provided."""


class SEMcpUntrustedTextInvalidText(SEInvalidMcpUntrustedTextException):
    """Exception raised when an invalid ``text`` is provided."""
