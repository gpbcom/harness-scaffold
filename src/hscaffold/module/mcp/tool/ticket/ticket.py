from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Type

# Third-party imports
from pydantic import BaseModel

# First-party imports
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.module.board.view.view import BoardView
from hscaffold.module.mcp.exception import SEMcpTicketUnknown, SEMcpToolArgumentMissing
from hscaffold.module.mcp.tool.board.board import BoardShowTool
from hscaffold.module.mcp.tool.tool import McpTool


class TicketStatusTool(McpTool):
    """Give the line of one ticket of the board.

    Attributes:
        OPERATION (ClassVar[McpOperation]): ``McpOperation.TICKET_STATUS``.
        OUTPUT_MODEL (ClassVar[Type[BaseModel]]): ``BoardTicketLine``.
        screens (BoardShowTool): The reader of the board screen the line is taken from.
        logger (Logger): The logger of the tool.
    """

    OPERATION: ClassVar[McpOperation] = McpOperation.TICKET_STATUS
    OUTPUT_MODEL: ClassVar[Type[BaseModel]] = BoardTicketLine

    def __init__(self, root: Path, board: Optional[BoardView] = None, logger: Optional[Logger] = None) -> None:
        """Create the tool.

        Args:
            root (Path): The project root.
            board (Optional[BoardView]): The reader of the board, one printing on stderr only when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.screens = BoardShowTool(root, board)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def answer(self, arguments: McpToolArguments) -> BoardTicketLine:
        """Read the line of the ticket asked about.

        Args:
            arguments (McpToolArguments): The arguments of the call, of which only ``ticket`` is read.

        Returns:
            BoardTicketLine: The line of the ticket.

        Raises:
            SEMcpToolArgumentMissing: If no ticket is given.
            SEMcpTicketUnknown: If no line of the board is the ticket's.
        """
        if arguments.ticket is None:
            self.logger.error("The ticket status is asked about without a ticket.")
            raise SEMcpToolArgumentMissing("The argument ticket is missing.", "Give a ticket ID such as T1.01.")
        screen = await self.screens.answer(McpToolArguments())
        for phase in screen.phases:
            for line in phase.tickets:
                if line.roadmap_id == arguments.ticket:
                    self.logger.info("Read the status of %s.", line.roadmap_id)
                    return line
        self.logger.error("The board has no ticket %s.", arguments.ticket)
        raise SEMcpTicketUnknown(f"The board has no ticket {arguments.ticket}.", "Give a ticket ID of the roadmap.")
