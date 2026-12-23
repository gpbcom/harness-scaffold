from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.run import TicketRun


class TicketRunFactory(RunnableFactory[TicketRun]):
    """Factory that builds the run of one ticket.

    Attributes:
        root (Path): The main checkout.
        ticket_id (str): The ticket.
        console (Optional[TerminalConsole]): The console to print through.
        adapter (Optional[AiToolAdapter]): The adapter that runs the agents.
        load (Optional[TicketTestLoad]): What checks that tests load.
        limit (Optional[LimitGate]): The limit of agents at once.
        routing (Optional[AgentRouting]): The tool of each agent kind.
        logger (Logger): The logger of the class.
    """

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        console: Optional[TerminalConsole] = None,
        adapter: Optional[AiToolAdapter] = None,
        load: Optional[TicketTestLoad] = None,
        limit: Optional[LimitGate] = None,
        routing: Optional[AgentRouting] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The ticket.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            adapter (Optional[AiToolAdapter]): The adapter, the configured one when ``None``.
            load (Optional[TicketTestLoad]): The test loader, one of the configuration when ``None``.
            limit (Optional[LimitGate]): The limit of agents, a default gate when ``None``.
            routing (Optional[AgentRouting]): The tool of each agent kind, the one the run builds when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.ticket_id = ticket_id
        self.console = console
        self.adapter = adapter
        self.load = load
        self.limit = limit
        self.routing = routing
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> TicketRun:
        """Build a new run.

        Returns:
            TicketRun: A new run, not yet initialised.
        """
        self.logger.debug("Creating the run of %s.", self.ticket_id)
        return TicketRun(
            self.root, self.ticket_id, self.console, self.adapter, self.load, self.limit, routing=self.routing
        )
