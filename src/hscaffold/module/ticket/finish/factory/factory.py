from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.module.ticket.finish.finish import TicketFinish


class TicketFinishFactory(RunnableFactory[TicketFinish]):
    """Factory that builds the finish of one ticket.

    Attributes:
        root (Path): The main checkout.
        ticket_id (str): The ticket.
        console (Optional[TerminalConsole]): The console to print through.
        host (Optional[GitHostAdapter]): The Git host adapter.
        logger (Logger): The logger of the class.
    """

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        console: Optional[TerminalConsole] = None,
        host: Optional[GitHostAdapter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The ticket.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            host (Optional[GitHostAdapter]): The Git host adapter, the configured one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.ticket_id = ticket_id
        self.console = console
        self.host = host
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> TicketFinish:
        """Build a new finish.

        Returns:
            TicketFinish: A new finish, not yet initialised.
        """
        self.logger.debug("Creating the finish of %s.", self.ticket_id)
        return TicketFinish(self.root, self.ticket_id, self.console, self.host)
