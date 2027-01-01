from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMcpJsonSchemaException(SEInvalidModelException):
    """Exception raised when an invalid McpJsonSchema is provided."""


class SEMcpJsonSchemaInvalidDefault(SEInvalidMcpJsonSchemaException):
    """Exception raised when an invalid ``default`` is provided."""


class SEMcpJsonSchemaInvalidEnum(SEInvalidMcpJsonSchemaException):
    """Exception raised when an invalid ``enum`` is provided."""


class SEMcpJsonSchemaInvalidFlag(SEInvalidMcpJsonSchemaException):
    """Exception raised when an invalid ``additional_properties`` is provided."""


class SEMcpJsonSchemaInvalidName(SEInvalidMcpJsonSchemaException):
    """Exception raised when an invalid ``name``, or a name given twice, is provided."""


class SEMcpJsonSchemaInvalidRequired(SEInvalidMcpJsonSchemaException):
    """Exception raised when an invalid ``required`` is provided."""


class SEMcpJsonSchemaInvalidSchemas(SEInvalidMcpJsonSchemaException):
    """Exception raised when an invalid ``defs``, ``any_of``, ``items`` or ``properties`` is provided."""


class SEMcpJsonSchemaInvalidText(SEInvalidMcpJsonSchemaException):
    """Exception raised when an invalid ``ref``, ``description``, ``pattern``, ``title`` or ``type`` is provided."""


class SEMcpJsonSchemaUnknownKey(SEInvalidMcpJsonSchemaException):
    """Exception raised when a key the schema does not know is provided."""
