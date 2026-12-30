from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.module.ticket.group.run.run import TicketGroupRun


class TicketGroupRunFactory(RunnableFactory[TicketGroupRun]):
    """Factory that builds the run of a group of tickets.

    Attributes:
        root (Path): The main checkout.
        refs (Sequence[str]): The references of the group.
        console (Optional[TerminalConsole]): The console to print through.
        adapter (Optional[AiToolAdapter]): The adapter that runs the agents.
        limit (Optional[LimitGate]): The limit of agents at once.
        force (bool): Whether a held ticket starts on the person's word.
        pilots (bool): Whether the pilot tickets of a phase start first.
        logger (Logger): The logger of the class.
    """

    def __init__(
        self,
        root: Path,
        refs: Sequence[str],
        console: Optional[TerminalConsole] = None,
        adapter: Optional[AiToolAdapter] = None,
        limit: Optional[LimitGate] = None,
        force: bool = False,
        pilots: bool = True,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            root (Path): The main checkout.
            refs (Sequence[str]): The references of the group.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[AiToolAdapter]): The adapter, the configured one when ``None``.
            limit (Optional[LimitGate]): The limit of agents, a default gate when ``None``.
            force (bool): Whether a held ticket starts on the person's word.
            pilots (bool): Whether the pilot tickets of a phase start first.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.refs = refs
        self.console = console
        self.adapter = adapter
        self.limit = limit
        self.force = force
        self.pilots = pilots
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> TicketGroupRun:
        """Build a new run.

        Returns:
            TicketGroupRun: A new run, not yet initialised.
        """
        self.logger.debug("Creating the run of %d references.", len(self.refs))
        return TicketGroupRun(
            self.root, self.refs, self.console, self.adapter, self.limit, force=self.force, pilots=self.pilots
        )
