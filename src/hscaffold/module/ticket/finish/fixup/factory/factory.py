from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.module.ticket.finish.fixup.fixup import TicketFixup


class TicketFixupFactory(RunnableFactory[TicketFixup]):
    """Factory that builds the fix-up of one finished ticket.

    Attributes:
        root (Path): The main checkout.
        ticket_id (str): The ticket.
        subject (str): What the fix-up fixes.
        paths (List[str]): The paths to commit.
        dry_run (bool): Whether nothing is committed nor pushed.
        console (Optional[TerminalConsole]): The console to print through.
        host (Optional[GitHostAdapter]): The Git host adapter.
        logger (Logger): The logger of the class.
    """

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        subject: str,
        paths: Sequence[str],
        dry_run: bool = False,
        console: Optional[TerminalConsole] = None,
        host: Optional[GitHostAdapter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The ticket.
            subject (str): What the fix-up fixes.
            paths (Sequence[str]): The paths to commit.
            dry_run (bool): Whether nothing is committed nor pushed.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            host (Optional[GitHostAdapter]): The Git host adapter, the configured one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.ticket_id = ticket_id
        self.subject = subject
        self.paths: List[str] = list(paths)
        self.dry_run = dry_run
        self.console = console
        self.host = host
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> TicketFixup:
        """Build a new fix-up.

        Returns:
            TicketFixup: A new fix-up, not yet initialised.
        """
        self.logger.debug("Creating the fix-up of %s.", self.ticket_id)
        return TicketFixup(self.root, self.ticket_id, self.subject, self.paths, self.dry_run, self.console, self.host)
