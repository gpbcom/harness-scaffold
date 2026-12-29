from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMcpToolEntryException(SEInvalidModelException):
    """Exception raised when an invalid McpToolEntry is provided."""


class SEMcpToolEntryInvalidDescription(SEInvalidMcpToolEntryException):
    """Exception raised when an invalid ``description`` is provided."""


class SEMcpToolEntryInvalidInputSchema(SEInvalidMcpToolEntryException):
    """Exception raised when an invalid ``input_schema`` is provided."""


class SEMcpToolEntryInvalidName(SEInvalidMcpToolEntryException):
    """Exception raised when an invalid ``name`` is provided."""


class SEMcpToolEntryInvalidOperation(SEInvalidMcpToolEntryException):
    """Exception raised when an invalid ``operation`` is provided."""


class SEMcpToolEntryInvalidOutputModel(SEInvalidMcpToolEntryException):
    """Exception raised when an invalid ``output_model`` is provided."""


class SEMcpToolEntryInvalidUntrusted(SEInvalidMcpToolEntryException):
    """Exception raised when an invalid ``untrusted`` is provided."""
