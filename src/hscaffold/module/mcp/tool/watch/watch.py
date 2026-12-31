from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Type

# Third-party imports
from pydantic import BaseModel

# First-party imports
from hscaffold.model.module.board.watch.table.table import WatchTable
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.module.board.watch.watch import BoardWatch
from hscaffold.module.mcp.tool.tool import McpTool


class PullRequestWatchTool(McpTool):
    """Give the watch of each open pull request.

    Attributes:
        OPERATION (ClassVar[McpOperation]): ``McpOperation.PULL_REQUEST_WATCH``.
        OUTPUT_MODEL (ClassVar[Type[BaseModel]]): ``WatchTable``.
        board (BoardWatch): The watch of the pull requests.
        logger (Logger): The logger of the tool.

    Notes:
        - **It only reads the watch: nothing is classified, started or written.**
    """

    OPERATION: ClassVar[McpOperation] = McpOperation.PULL_REQUEST_WATCH
    OUTPUT_MODEL: ClassVar[Type[BaseModel]] = WatchTable

    def __init__(self, root: Path, board: Optional[BoardWatch] = None, logger: Optional[Logger] = None) -> None:
        """Create the tool.

        Args:
            root (Path): The project root.
            board (Optional[BoardWatch]): The watch to read, that of ``root`` when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.board = board if board else BoardWatch(root)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def answer(self, arguments: McpToolArguments) -> WatchTable:
        """Read the watches, from the host only when a refresh is asked for.

        Args:
            arguments (McpToolArguments): The arguments of the call, of which only ``refresh`` is read.

        Returns:
            WatchTable: The watches as last written, or as the host gives them when ``refresh`` is true.

        Raises:
            SEBoardConfigRefused: When a refresh is asked for and ``harness.yaml`` cannot be used.
            SEBoardModuleOff: When a refresh is asked for and the board module is off.
            SEGitHostUnauthorizedError: If the host refuses the credential.
            SECredentialError: If the credential cannot be read.
        """
        table = await self.board.read(refresh=arguments.refresh is True)
        self.logger.info("Read the watches of %d pull requests.", len(table.watches))
        return table
