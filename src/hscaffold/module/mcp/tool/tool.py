from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import ClassVar, Optional, Type

# Third-party imports
from pydantic import BaseModel

# First-party imports
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation


class McpTool(ABC):
    """The base of every tool of the read-only MCP server.

    Attributes:
        OPERATION (ClassVar[McpOperation]): The operation of the catalogue the tool answers.
        OUTPUT_MODEL (ClassVar[Type[BaseModel]]): The model of the answer.
        logger (Logger): The logger of the tool.

    Notes:
        - **A tool only reads,** and prints nothing on stdout, which carries the protocol.
    """

    OPERATION: ClassVar[McpOperation]
    OUTPUT_MODEL: ClassVar[Type[BaseModel]]

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the tool.

        Args:
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    async def answer(self, arguments: McpToolArguments) -> BaseModel:
        """Answer one call of the tool.

        Args:
            arguments (McpToolArguments): The validated arguments of the call.

        Returns:
            BaseModel: The answer, an ``OUTPUT_MODEL``.
        """
