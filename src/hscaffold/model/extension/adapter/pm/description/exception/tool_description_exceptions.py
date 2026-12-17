from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidToolDescriptionException(SEInvalidModelException):
    """Exception raised when an invalid ToolDescription is provided."""


class SEToolDescriptionInvalidCapabilities(SEInvalidToolDescriptionException):
    """Exception raised when an invalid ``capabilities`` is provided."""


class SEToolDescriptionInvalidInterfaceVersion(SEInvalidToolDescriptionException):
    """Exception raised when an invalid ``interface_version`` is provided."""


class SEToolDescriptionInvalidToolId(SEInvalidToolDescriptionException):
    """Exception raised when an invalid ``tool_id`` is provided."""
