from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Type

# Third-party imports
from pydantic import BaseModel

# First-party imports
from hscaffold.model.module.mcp.argument.argument import McpToolArguments
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.model.module.mcp.progress.progress import TicketProgress
from hscaffold.module.mcp.exception import SEMcpTicketUnknown, SEMcpToolArgumentMissing
from hscaffold.module.mcp.tool.tool import McpTool
from hscaffold.module.ticket.progress.progress import TicketProgressFile


class ProgressReportTool(McpTool):
    """Give the assumptions, events and follow-ups of one ticket.

    Attributes:
        OPERATION (ClassVar[McpOperation]): ``McpOperation.PROGRESS_REPORT``.
        OUTPUT_MODEL (ClassVar[Type[BaseModel]]): ``TicketProgress``.
        TICKETS_FOLDER (ClassVar[str]): The folder of the tickets, under the project root.
        root (Path): The project root.
        logger (Logger): The logger of the tool.
    """

    OPERATION: ClassVar[McpOperation] = McpOperation.PROGRESS_REPORT
    OUTPUT_MODEL: ClassVar[Type[BaseModel]] = TicketProgress
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the tool.

        Args:
            root (Path): The project root.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.root = root

    ############################
    # Publicly Exposed Methods #
    ############################

    async def answer(self, arguments: McpToolArguments) -> TicketProgress:
        """Read the progress of the ticket asked about.

        Args:
            arguments (McpToolArguments): The arguments of the call, of which only ``ticket`` is read.

        Returns:
            TicketProgress: The progress, with empty lists when the ticket has no progress file.

        Raises:
            SEMcpToolArgumentMissing: If no ticket is given.
            SEMcpTicketUnknown: If the ticket has no folder.
        """
        if arguments.ticket is None:
            self.logger.error("The progress is asked about without a ticket.")
            raise SEMcpToolArgumentMissing("The argument ticket is missing.", "Give a ticket ID such as T1.01.")
        folder = self.root / self.TICKETS_FOLDER / arguments.ticket
        if not folder.is_dir():
            self.logger.error("The ticket %s has no folder.", arguments.ticket)
            raise SEMcpTicketUnknown(
                f"The ticket {arguments.ticket} has no folder in {self.TICKETS_FOLDER}.",
                "Give the ID of a ticket that was planned.",
            )
        file = TicketProgressFile(folder)
        progress = TicketProgress.model_validate(
            {
                "ticket": arguments.ticket,
                "assumptions": file.assumptions(),
                "events": file.events(),
                "follow-ups": file.follow_ups(),
            }
        )
        self.logger.info("Read the progress of %s.", arguments.ticket)
        return progress
