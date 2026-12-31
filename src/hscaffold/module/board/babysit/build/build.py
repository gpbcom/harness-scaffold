from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.ticket.exception import SETicketError
from hscaffold.module.ticket.run.factory.factory import TicketRunFactory


class FixBuild:
    """The build of a fix round: the run of the ticket's own flow (UC-F6-09, UC-F5-05, UC-F5-06).

    Attributes:
        root (Path): The main checkout.
        console (Optional[TerminalConsole]): The console of the run, a new one of the run when ``None``.
        logger (Logger): The logger of the build.
    """

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the build.

        Args:
            root (Path): The main checkout.
            console (Optional[TerminalConsole]): The console to use, a new one of the run when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def build(self, ticket_id: str) -> Optional[str]:
        """Run the waves left of a ticket, its done check, its review and its explanation.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            Optional[str]: ``None`` when the run ends well, else why the tickets module stopped it.
        """
        try:
            await TicketRunFactory(self.root, ticket_id, self.console).create().execute()
        except SETicketError as error:
            self.logger.warning("The build of the fixes stopped: %s.", type(error).__name__)
            return error.cause
        self.logger.info("Built the fixes of %s.", ticket_id)
        return None
