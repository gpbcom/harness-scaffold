from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode


class SEMcpError(SEError):
    """Base class for every error raised by the MCP module.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.FAILURE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE


class SEMcpAnswerUnrestorable(SEMcpError):
    """Raised when an answer cannot be turned back into its output model."""


class SEMcpBoardUnreadable(SEMcpError):
    """Raised when the board cannot be read for a tool."""


class SEMcpCatalogMismatch(SEMcpError):
    """Raised when the catalogue of tools and the server's operations disagree."""


class SEMcpCatalogUnreadable(SEMcpError):
    """Raised when the ``mcp`` section of ``app.yaml`` cannot be read or is refused."""


class SEMcpLibraryMissing(SEMcpError):
    """Raised when the optional MCP library is not installed."""


class SEMcpTicketUnknown(SEMcpError):
    """Raised when a tool is asked about a ticket that does not exist.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEMcpToolArgumentMissing(SEMcpError):
    """Raised when a tool call lacks a required argument.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEMcpToolArgumentsInvalid(SEMcpError):
    """Raised when the arguments of a tool call are refused.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE


class SEMcpToolUnknown(SEMcpError):
    """Raised when a client calls a tool that does not exist.

    Attributes:
        EXIT_CODE (ClassVar[ExitCode]): The exit code of the error, ``ExitCode.USAGE``.
    """

    EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
