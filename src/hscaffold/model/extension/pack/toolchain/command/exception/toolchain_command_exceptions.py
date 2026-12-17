from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidToolchainCommandException(SEInvalidModelException):
    """Exception raised when an invalid ToolchainCommand is provided."""


class SEToolchainCommandInvalidArguments(SEInvalidToolchainCommandException):
    """Exception raised when invalid ``arguments`` are provided."""


class SEToolchainCommandInvalidCostClass(SEInvalidToolchainCommandException):
    """Exception raised when an invalid ``cost_class`` is provided."""


class SEToolchainCommandInvalidName(SEInvalidToolchainCommandException):
    """Exception raised when an invalid ``name`` is provided."""


class SEToolchainCommandInvalidWorkingFolder(SEInvalidToolchainCommandException):
    """Exception raised when an invalid ``working_folder`` is provided."""
