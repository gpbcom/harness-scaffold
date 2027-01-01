from __future__ import annotations

from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidMcpServerEntryException(SEInvalidModelException):
    """Base class of every exception raised while validating a McpServerEntry."""


class SEMcpServerEntryInvalidName(SEInvalidMcpServerEntryException):
    """Raised when ``name`` is invalid."""


class SEMcpServerEntryInvalidServer(SEInvalidMcpServerEntryException):
    """Raised when ``server`` is invalid."""
