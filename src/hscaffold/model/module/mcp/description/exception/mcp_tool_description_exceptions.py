from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMcpToolDescriptionException(SEInvalidModelException):
    """Exception raised when an invalid McpToolDescription is provided."""


class SEMcpToolDescriptionInvalidDescription(SEInvalidMcpToolDescriptionException):
    """Exception raised when an invalid ``description`` is provided."""


class SEMcpToolDescriptionInvalidInputSchema(SEInvalidMcpToolDescriptionException):
    """Exception raised when an invalid ``input_schema`` is provided."""


class SEMcpToolDescriptionInvalidName(SEInvalidMcpToolDescriptionException):
    """Exception raised when an invalid ``name`` is provided."""


class SEMcpToolDescriptionInvalidOutputModel(SEInvalidMcpToolDescriptionException):
    """Exception raised when an invalid ``output_model`` is provided."""


class SEMcpToolDescriptionInvalidOutputSchema(SEInvalidMcpToolDescriptionException):
    """Exception raised when an invalid ``output_schema`` is provided."""
