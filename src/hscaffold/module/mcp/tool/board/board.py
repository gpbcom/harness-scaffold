from __future__ import annotations

# Standard library imports
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Type

# Third-party imports
from pydantic import BaseModel

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.board.view.screen.screen import BoardScreen
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.module.board.exception import SEBoardError
from hscaffold.module.board.view.view import BoardView
from hscaffold.module.mcp.exception import SEMcpBoardUnreadable
from hscaffold.module.mcp.tool.tool import McpTool


class BoardShowTool(McpTool):
    """Give the board screen of the project, without syncing with the board tool.

    Attributes:
        OPERATION (ClassVar[McpOperation]): ``McpOperation.BOARD_SHOW``.
        OUTPUT_MODEL (ClassVar[Type[BaseModel]]): ``BoardScreen``.
        board (BoardView): The reader of the board.
        logger (Logger): The logger of the tool.
    """

    OPERATION: ClassVar[McpOperation] = McpOperation.BOARD_SHOW
    OUTPUT_MODEL: ClassVar[Type[BaseModel]] = BoardScreen

    def __init__(self, root: Path, board: Optional[BoardView] = None, logger: Optional[Logger] = None) -> None:
        """Create the tool.

        Args:
            root (Path): The project root.
            board (Optional[BoardView]): The reader of the board, one printing on stderr only when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.board = (
            board if board else BoardView(root, console=TerminalConsole(ModeProbe(plain=True, stdout=sys.stderr)))
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    async def answer(self, arguments: McpToolArguments) -> BoardScreen:
        """Read the board screen of the phase asked about, or of every phase.

        Args:
            arguments (McpToolArguments): The arguments of the call, of which only ``phase`` is read.

        Returns:
            BoardScreen: The board screen.

        Raises:
            SEMcpBoardUnreadable: If the configuration is refused, the roadmap is malformed or the phase is unknown.
        """
        try:
            code, screen = await self.board.screen(False, arguments.phase)
        except SEBoardError as error:
            self.logger.error("The board cannot be read: %s.", type(error).__name__)
            raise SEMcpBoardUnreadable(error.cause, error.action) from error
        if screen is None:
            self.logger.error("The board gave no screen, with the exit code %d.", int(code))
            raise SEMcpBoardUnreadable(
                "The board cannot be read: the roadmap is malformed or the phase is unknown.",
                "Run hscaffold board to see why.",
            )
        self.logger.info("Read the board with %d phases.", len(screen.phases))
        return screen
